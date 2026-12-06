import os
import sys

from anthropic import Anthropic

from config import MAX_CONTINUATIONS
from display import (console, render_verdict, show_raw_answer, show_retry,
                     show_search, show_warning)
from fact_checker import ask_claude, extract_verdict


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Please set the ANTHROPIC_API_KEY environment variable.")
        sys.exit(1)

    client = Anthropic()
    history = []

    console.print("\n🤖 Ready. Let's investigate the real news...🕵️.")
    console.print("Type 'exit' to quit.\n")

    while True:
        try:
            user_message = console.input("[bold]You:[/bold] ").strip()
        except (EOFError, KeyboardInterrupt):
            print("See you!")
            break

        if user_message.lower() == "exit":
            print("See you!")
            break
        if not user_message:
            continue

        history.append({"role": "user", "content": user_message})

        with console.status("Investigating...", spinner="dots"):
            message = ask_claude(client, history,
                                 on_search=show_search, on_retry=show_retry)

        if message.stop_reason == "pause_turn":
            show_warning(f"Answer still paused after {MAX_CONTINUATIONS} "
                         "continuations; it may be incomplete.")

        data = extract_verdict(message)
        if data is None:
            show_raw_answer(message)
        else:
            render_verdict(data)
        console.print()


if __name__ == "__main__":
    main()
