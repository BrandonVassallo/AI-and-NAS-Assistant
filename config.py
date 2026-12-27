"""Settings you may want to change."""
MODEL = "qwen3.5:4b"
OLLAMA_URL = "http://localhost:11434/api/chat"
CONTEXT_LENGTH = 8192      # tokens the model can hold
MAX_PAGE_CHARS = 8000      # roughly 2,000 tokens of page text
MAX_ANSWER_TOKENS = 250
TIMEOUT_SECONDS = 600

SEARCH_URL = "https://api.you.com/mcp?profile=free"
MAX_SEARCH_CHARS = 3000    # search result text given to the model
HISTORY_TURNS = 3          # past exchanges remembered
