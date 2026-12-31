"""Settings you may want to change."""
MODEL = "gemma4:12b"
OLLAMA_URL = "http://localhost:11434/api/chat"
CONTEXT_LENGTH = 8192      # tokens the model can hold
MAX_PAGE_CHARS = 8000      # roughly 2,000 tokens of page text
MAX_ANSWER_TOKENS = 250
TIMEOUT_SECONDS = 600

SEARCH_URL = "http://localhost:8080/search"
MAX_SEARCH_CHARS = 3000    # search result text given to the model
HISTORY_TURNS = 3          # past exchanges remembered

# Research mode: several pages and longer answers
RESEARCH_PAGES = 4             # pages read for research, essays and comparisons
RESEARCH_CANDIDATES = 8        # search results to try, in case some pages fail
RESEARCH_PAGE_CHARS = 14000    # total web text given to the model
RESEARCH_ANSWER_TOKENS = 600   # "research" and "compare"
LONG_ANSWER_TOKENS = 1500      # "essay" and "report"
LIMIT_ANSWER_TOKENS = 2000     # ceiling when you ask for a word count