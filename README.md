# Truthlens 🔍

A command-line fact-checking assistant. Paste a news headline or claim, and
truthlens searches the web for corroborating or contradicting sources, then
gives you a verdict with a confidence level and the sources it used.

> **Note:** truthlens doesn't "know the truth". It investigates and argues,
> showing its sources so you can check its reasoning. Treat its output as a
> starting point for verification, not as a final ruling.

## How it works

1. You type a claim or headline.
2. Claude searches the web using Anthropic's native `web_search` tool
   (executed server-side by the API, no extra search API key needed).
3. Claude first looks for an existing check from the professional
   fact-checkers listed in `TRUSTED_SOURCES` (Maldita, Newtral, Snopes...)
   and gives it the most weight. If none has checked the claim, it searches
   reliable general sources. Each search query is shown live.
4. The answer always comes in a fixed format, enforced by the API with
   structured outputs (a JSON schema):
   - `verdict`: `true`, `mostly_true`, `mixed`, `mostly_false`, `false` or
     `unverifiable` (when the evidence is unclear or insufficient)
   - `confidence`: `high`, `medium` or `low`
   - `summary`: a short explanation of the evidence
   - `sources`: title, URL and whether each one supports, contradicts or only
     gives context to the claim
5. The verdict is rendered as a coloured panel in the terminal. Sources from
   `TRUSTED_SOURCES` domains are marked with a `✔ fact-checker` badge.

The conversation history keeps the full message blocks (searches included),
so follow-up messages can build on earlier ones. Every answer, follow-ups
included, uses the verdict format.

## Requirements

- Python 3.9+
- An Anthropic API key with available credit

## Setup

```bash
pip install anthropic rich
```

Set your API key as an environment variable.

macOS / Linux:
```bash
export ANTHROPIC_API_KEY="your-key-here"
```

Windows (PowerShell):
```powershell
$env:ANTHROPIC_API_KEY="your-key-here"
```

## Usage

```bash
python truthlens_main.py
```

Example session:

```
You: Is it true that <headline goes here>?
   🔎 Searching: <query>
┌─ 🔍 Truthlens verdict ─────────────────────────────────────┐
│  🟠 MOSTLY FALSE    Confidence: ●●○ medium                 │
│                                                            │
│  <short summary of the evidence>                           │
│                                                            │
│                  Source                                    │
│   ──────────────────────────────────────────────────────   │
│    contradicts   Source title                              │
│                  https://example.com/article               │
└────────────────────────────────────────────────────────────┘
```

Type `exit` to quit.

## Configuration

Settings live in `config.py`:

| Setting | Description |
|---|---|
| `MODEL_CLAUDE` | Claude model used for the analysis |
| `MAX_TOKENS` | Maximum length of each answer |
| `MAX_RETRIES` | Retries (with exponential backoff) when the API is overloaded (HTTP 529) |
| `MAX_CONTINUATIONS` | Times a turn paused by the API (`pause_turn`) is resumed automatically |
| `TRUSTED_SOURCES` | Fact-checker domains searched first and badged in the panel (subdomains included) |
| `max_uses` (in `TOOLS`) | Maximum web searches per question, which also caps cost |

## Project structure

| File | Contents |
|---|---|
| `truthlens_main.py` | Entry point: the conversation loop |
| `config.py` | Settings (model, limits, tools) |
| `fact_checker.py` | Talks to Claude: system prompt, verdict schema, retries and `pause_turn` handling. It doesn't print; it reports progress through callbacks |
| `display.py` | Terminal output with `rich`: the verdict panel, searches and warnings |

## Cost

Web search is billed per search on top of regular token usage. `max_uses`
limits how many searches Claude can run per question.

## Known limitations

- A language model can't verify facts by itself: results depend on what the
  web search finds, and sources can be wrong, biased or outdated.
- Sources are listed by Claude inside the structured answer, not taken from
  the API's citation metadata, so double-check that each link says what the
  verdict claims.

## Roadmap

- [x] Handle `pause_turn` continuation
- [ ] Restrict searches to trusted domains (`allowed_domains`)
- [ ] Add Google Fact Check Tools API as a second tool (existing fact-checks
      from professional organizations)
- [x] Structured output (verdict, confidence, sources) instead of free text
- [ ] Packaged CLI: `truthlens check "headline"`