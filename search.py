"""Web search through a self-hosted SearXNG instance."""
import json
import urllib.parse
import urllib.request

import config


def web_search(query, count=5):
    """Search SearXNG and return the top results as text.

    Args:
        query: The words to search for.
        count: The most results to return.

    Returns:
        One block per result: title, address and summary.
    """
    params = urllib.parse.urlencode({"q": query, "format": "json"})
    with urllib.request.urlopen(f"{config.SEARCH_URL}?{params}", timeout=30) as response:
        results = json.load(response).get("results", [])[:count]
    # chat.py picks source links out of this text, so keep each address in it
    return "\n\n".join(
        f"{r.get('title', '')}\n{r.get('url', '')}\n{r.get('content', '')}"
        for r in results
    )