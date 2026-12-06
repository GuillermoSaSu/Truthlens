"""Settings you may want to tweak."""

MODEL_CLAUDE = "claude-sonnet-5"
TOP_K = 3
# Output budget per answer. Claude's (adaptive) thinking also counts here, so
# keep it generous: a cut-off answer can't be read as a verdict.
MAX_TOKENS = 16000
MAX_RETRIES = 5  # retries with exponential backoff when the API is overloaded (529)
MAX_CONTINUATIONS = 5  # max times to resume a turn the API paused (pause_turn)

# Fact-checkers Claude searches first, and that the verdict panel marks with
# a badge. Plain domains: subdomains (www., etc.) count too.
TRUSTED_SOURCES = [
    "maldita.es",
    "newtral.es",
    "verifica.efe.com",
    "factual.afp.com",
    "factcheck.afp.com",
    "snopes.com",
    "politifact.com",
    "factcheck.org",
    "fullfact.org",
    "leadstories.com",
]

TOOLS = [
    # max_uses caps the web searches per question, and with them the cost.
    {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}
]
