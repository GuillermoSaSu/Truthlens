"""Talks to Claude: sends the conversation and returns the verdict.

Nothing here prints. Callers that want to show progress pass callbacks.
"""

import json
import time
from urllib.parse import urlparse

from anthropic import APIStatusError

from config import (MAX_CONTINUATIONS, MAX_RETRIES, MAX_TOKENS, MODEL_CLAUDE,
                    TOOLS, TRUSTED_SOURCES)

SYSTEM_PROMPT = (
    "You are a fact-checking assistant. For every news claim the user gives you, "
    "ALWAYS use web_search to find corroborating or contradicting sources before "
    "answering — never rely only on your own knowledge. "
    "Start by checking whether a professional fact-checker has already verified "
    "the claim: search these sites first, for example with site: queries: "
    + ", ".join(TRUSTED_SOURCES) + ". "
    "If one of them has checked it, give that check the most weight and cite it. "
    "If none has, or the claim is too recent, search reliable general sources "
    "(official sources, established news outlets) instead. Then give a verdict with "
    "a confidence level (high/medium/low) and a summary of the evidence in 2 to 4 "
    "sentences, written in the same language as the user's message. List at most "
    "5 sources, the most relevant ones, and only sources you actually found with "
    "web_search, with their exact title and URL; say whether each one supports "
    "or contradicts the claim or only gives context. "
    "If the evidence is unclear or insufficient, use the verdict 'unverifiable' "
    "and say so explicitly in the summary."
)

# Fixed format of every answer, enforced by the API (structured outputs).
VERDICT_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {
            "type": "string",
            "enum": ["true", "mostly_true", "mixed", "mostly_false",
                     "false", "unverifiable"],
        },
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "summary": {"type": "string"},
        "sources": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "url": {"type": "string"},
                    "stance": {
                        "type": "string",
                        "enum": ["supports", "contradicts", "context"],
                    },
                },
                "required": ["title", "url", "stance"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["verdict", "confidence", "summary", "sources"],
    "additionalProperties": False,
}

OUTPUT_CONFIG = {"format": {"type": "json_schema", "schema": VERDICT_SCHEMA}}


def stream_turn(client, history, on_search=None, on_retry=None):
    """Run one API call.

    on_search(query) is called for each web search as it happens.
    on_retry(wait, attempt, max_attempts) is called before waiting to retry
    when the API is overloaded (529).
    """
    for tried in range(1, MAX_RETRIES + 1):
        try:
            with client.messages.stream(
                    model=MODEL_CLAUDE,
                    max_tokens=MAX_TOKENS,
                    system=SYSTEM_PROMPT,
                    tools=TOOLS,
                    output_config=OUTPUT_CONFIG,
                    messages=history,
            ) as stream:
                for event in stream:
                    if (on_search
                            and event.type == "content_block_stop"
                            and event.content_block.type == "server_tool_use"):
                        on_search(event.content_block.input.get("query", ""))
                return stream.get_final_message()
        except APIStatusError as e:
            if e.status_code == 529 and tried < MAX_RETRIES:
                wait = 2 ** tried
                if on_retry:
                    on_retry(wait, tried, MAX_RETRIES)
                time.sleep(wait)
            else:
                raise


def ask_claude(client, history, on_search=None, on_retry=None):
    """Get Claude's complete answer, resuming the turn if the API pauses it.

    The answer is appended to history. If it is still paused after
    MAX_CONTINUATIONS resumes, the returned message has
    stop_reason == "pause_turn".
    """
    for _ in range(MAX_CONTINUATIONS + 1):
        message = stream_turn(client, history, on_search, on_retry)
        # The assistant turn (searches, results and text so far) goes into
        # the history; on pause_turn, calling again with it lets Claude
        # resume exactly where it stopped.
        history.append({"role": "assistant", "content": message.content})
        if message.stop_reason != "pause_turn":
            break
    return message


def is_trusted_source(url):
    """True if the URL belongs to one of the TRUSTED_SOURCES domains."""
    host = (urlparse(url).hostname or "").lower()
    return any(host == domain or host.endswith("." + domain)
               for domain in TRUSTED_SOURCES)


def extract_verdict(message):
    """Return the verdict dict, or None if the answer isn't valid JSON."""
    # The JSON is the text written after the last search.
    text_parts = []
    for block in message.content:
        if block.type == "text":
            text_parts.append(block.text)
        else:
            text_parts = []
    try:
        return json.loads("".join(text_parts))
    except json.JSONDecodeError:
        return None
