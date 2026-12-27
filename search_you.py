"""Web search through You.com's free MCP server. Replace this file to switch services."""
import json
import urllib.error
import urllib.parse
import urllib.request

import config


def _open(url, data, headers, redirects=3):
    """POST, following 307/308 redirects (urllib will not do this itself)."""
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        return urllib.request.urlopen(request, timeout=30)
    except urllib.error.HTTPError as error:
        location = error.headers.get("Location")
        if error.code not in (307, 308) or not location or not redirects:
            raise
        new_url = urllib.parse.urljoin(url, location)
        old, new = urllib.parse.urlsplit(url), urllib.parse.urlsplit(new_url)
        if new.hostname != old.hostname or (old.scheme == "https" and new.scheme != "https"):
            raise RuntimeError(f"Search redirected somewhere unexpected: {new_url}")
        return _open(new_url, data, headers, redirects - 1)


def _post(message, session_id=None):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "local-assistant/0.1",
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    with _open(config.SEARCH_URL, json.dumps(message).encode(), headers) as response:
        session_id = response.headers.get("Mcp-Session-Id", session_id)
        if "id" not in message:          # notifications get no reply
            return None, session_id
        if "text/event-stream" in response.headers.get("Content-Type", ""):
            for line in response:
                if line.startswith(b"data:"):
                    reply = json.loads(line[5:])
                    if reply.get("id") == message["id"]:
                        return reply, session_id
            raise RuntimeError("Search service sent no reply.")
        return json.load(response), session_id


def web_search(query):
    """Return the search results as text."""
    _, session = _post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "local-assistant", "version": "0.1"}}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
    reply, _ = _post({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "you-search", "arguments": {"query": query}}}, session)
    if "error" in reply:
        raise RuntimeError(reply["error"].get("message", "Search failed."))
    result = reply["result"]
    text = "\n".join(part.get("text", "") for part in result.get("content", []))
    if result.get("isError"):
        raise RuntimeError(text or "Search failed.")
    return text
