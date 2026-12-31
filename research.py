"""Decide how deep to go, and read several web pages at once."""
import re
from concurrent.futures import ThreadPoolExecutor

import config
from web import download, html_to_text, select_relevant

# Words that ask for several sources
DEEP_PATTERN = re.compile(r"\b(research\w*|compar\w+|essays?|reports?)\b", re.I)
# Words that ask for a long written answer
LONG_PATTERN = re.compile(r"\b(essays?|reports?)\b", re.I)
# A requested length, such as "800 word" or "1,000-word"
WORDS_PATTERN = re.compile(r"\b(\d{1,2},\d{3}|\d{3,4})[\s-]*words?\b", re.I)


def plan(message):
    """Choose how to handle a message, based on the words in it.

    Args:
        message: What the user typed.

    Returns:
        A tuple (deep, max_tokens, words). deep is True if several pages
        should be read. max_tokens limits the answer length. words is the
        requested word count, or None.
    """
    # Ignore links, so an address containing "report" does not count
    text = re.sub(r"https?://\S+", " ", message)
    found = WORDS_PATTERN.search(text)
    words = int(found.group(1).replace(",", "")) if found else None

    if words:
        # A word is about 1.3 to 1.5 tokens, plus some spare room
        tokens = min(int(words * 1.6), config.LIMIT_ANSWER_TOKENS)
        return True, tokens, words
    if LONG_PATTERN.search(text):
        return True, config.LONG_ANSWER_TOKENS, None
    if DEEP_PATTERN.search(text):
        return True, config.RESEARCH_ANSWER_TOKENS, None
    return False, config.MAX_ANSWER_TOKENS, None


def _read_page(url):
    """Download one page as text.

    Args:
        url: Address of the page.

    Returns:
        The page text, or an empty string if it could not be read.
    """
    try:
        return html_to_text(download(url))
    except Exception as error:  # one bad page must not stop the others
        print(f"  (skipped {url}: {error})")
        return ""


def read_pages(urls, limit):
    """Download pages in parallel and keep the first readable ones.

    Args:
        urls: Addresses in order of preference.
        limit: The most pages to keep.

    Returns:
        A list of (url, text) pairs, in the same order as urls.
    """
    pages = []
    with ThreadPoolExecutor(max_workers=config.RESEARCH_PAGES) as pool:
        # Work in batches, so spare addresses are only used if some fail
        start = 0
        while start < len(urls) and len(pages) < limit:
            batch = urls[start:start + limit - len(pages)]
            start += len(batch)
            for url, text in zip(batch, pool.map(_read_page, batch)):
                if text:
                    pages.append((url, text))
    return pages


def combine(pages, question, total_chars):
    """Give each page an equal share of the space the model can read.

    Args:
        pages: A list of (url, text) pairs.
        question: Words used to pick the relevant parts of each page.
        total_chars: The most page text to return, not counting labels.

    Returns:
        The selected text, labelled by source.
    """
    if not pages:
        return ""
    share = total_chars // len(pages)
    return "\n\n".join(
        f"Source {number} ({url}):\n{select_relevant(text, question, share)}"
        for number, (url, text) in enumerate(pages, 1)
    )
