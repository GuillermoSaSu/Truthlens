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
3. It answers with a verdict (`high` / `medium` / `low` confidence) and says
   explicitly when the evidence is unclear or insufficient.
4. The sources cited in the answer are printed at the end of each response.

The conversation history keeps the full message blocks (searches and
citations included), so you can ask follow-up questions like
"which sources support that?".

## Requirements

- Python 3.9+
- An Anthropic API key with available credit

## Setup

```bash
pip install anthropic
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
python main.py
```

Example session:

```
You: Is it true that <headline goes here>?
Claude: <verdict, confidence level and reasoning>
   📎 Source title — https://example.com/article
```

Type `exit` to quit.

## Configuration

Settings live at the top of the script:

| Setting | Description |
|---|---|
| `MODEL_CLAUDE` | Claude model used for the analysis |
| `MAX_TOKENS` | Maximum length of each answer |
| `MAX_RETRIES` | Retries (with exponential backoff) when the API is overloaded (HTTP 529) |
| `max_uses` (in `TOOLS`) | Maximum web searches per question, which also caps cost |

## Cost

Web search is billed per search on top of regular token usage. `max_uses`
limits how many searches Claude can run per question.

## Known limitations

- A language model can't verify facts by itself: results depend on what the
  web search finds, and sources can be wrong, biased or outdated.
- Long searches may end with `stop_reason == "pause_turn"`; continuing a
  paused turn is not handled yet.
- Citations only appear for claims Claude actually backs with a search result.

## Roadmap

- [ ] Handle `pause_turn` continuation
- [ ] Restrict searches to trusted domains (`allowed_domains`)
- [ ] Add Google Fact Check Tools API as a second tool (existing fact-checks
      from professional organizations)
- [ ] Structured output (verdict, confidence, sources) instead of free text
- [ ] Packaged CLI: `truthlens check "headline"`