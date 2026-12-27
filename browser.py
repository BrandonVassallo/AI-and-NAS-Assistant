"""Load a page in a real browser, for pages that fill in with JavaScript."""


def render(url):
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        raise RuntimeError("Playwright is not installed.")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            response = page.goto(url, wait_until="domcontentloaded", timeout=60000)
            if response and response.status >= 400:
                raise RuntimeError(f"The site refused the page (HTTP {response.status}).")
            try:
                page.wait_for_selector("table tbody tr td", timeout=15000)
            except Error:
                pass  # page may have no table: keep whatever loaded
            html = page.content()
            browser.close()
        return html
    except Error as error:
        raise RuntimeError(f"Browser could not load the page: {error}")
