"""Ask a question about a web page. Run: python ask.py"""
import time
import urllib.error

import config
from llm import ask_model
from web import fetch_text, select_relevant


def main():
    url = input("Web address: ").strip()
    question = input("Question: ").strip()
    start = time.time()
    try:
        text = fetch_text(url)
        if not text:
            print("No readable text found on that page.")
            return
        excerpt = select_relevant(text, question, config.MAX_PAGE_CHARS)
        print(f"Read {len(excerpt)} characters. Thinking...\n")
        for piece in ask_model(question, excerpt):
            print(piece, end="", flush=True)
    except urllib.error.HTTPError as error:
        print("Request failed:", error.code, error.read().decode(errors="replace")[:500])
    except (OSError, ValueError, RuntimeError) as error:
        print("Error:", error)
    print(f"\n\nTook {time.time() - start:.0f} seconds.")


if __name__ == "__main__":
    main()
