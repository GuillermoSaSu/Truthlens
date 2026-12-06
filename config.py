"""Settings you may want to tweak."""

MODEL_CLAUDE = "claude-sonnet-5"
TOP_K = 3
MAX_TOKENS = 1024
MAX_RETRIES = 5  # retries with exponential backoff when the API is overloaded (529)
MAX_CONTINUATIONS = 5  # max times to resume a turn the API paused (pause_turn)

TOOLS = [
    # max_uses caps the web searches per question, and with them the cost.
    {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}
]
