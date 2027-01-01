"""Download a page and keep the parts relevant to a question."""
import re
import urllib.request
from html.parser import HTMLParser

from browser import render
from style import debug
from tables import read_tables

SKIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "noscript", "svg"}
BLOCK_TAGS = {"p", "div", "li", "tr", "br", "section", "table", "h1", "h2", "h3", "h4"}
STOP_WORDS = {"the", "and", "for", "what", "with", "how", "does", "this", "that",
              "are", "can", "should", "need", "look"}


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip_depth += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)


def html_to_text(html):
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    lines = (" ".join(line.split()) for line in "".join(parser.parts).split("\n"))
    return "\n".join(line for line in lines if line)


def needs_browser(html):
    """True if the plain download looks incomplete."""
    if "<table" in html.lower():
        tables = read_tables(html)
        return not tables or any(table.empty for table in tables)
    return len(html_to_text(html)) < 500


def download(url):
    """Plain download first; use a browser only if the content is missing.

    A refusal such as 403 is raised as-is, not worked around.
    """
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("The address must start with http:// or https://")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        html = response.read(5_000_000).decode(charset, errors="replace")
    if needs_browser(html):
        debug("(loading the page in a browser)")
        try:
            return render(url)
        except RuntimeError as error:
            debug(f"({error})")
    return html


def fetch_text(url):
    return html_to_text(download(url))


def select_relevant(text, question, max_chars):
    """Return the chunks that share the most words with the question."""
    if len(text) <= max_chars:
        return text
    chunks, current = [], ""
    for line in text.split("\n"):
        current += line[:600] + "\n"
        if len(current) >= 600:
            chunks.append(current)
            current = ""
    if current:
        chunks.append(current)

    words = {w for w in re.findall(r"[a-z0-9.]{3,}", question.lower())} - STOP_WORDS
    ranked = sorted(range(len(chunks)),
                    key=lambda i: -sum(w in chunks[i].lower() for w in words))
    chosen, size = [], 0
    for i in ranked:
        if size + len(chunks[i]) <= max_chars:
            chosen.append(i)
            size += len(chunks[i])
    return "".join(chunks[i] for i in sorted(chosen))