import os
import sys
import time

from anthropic import Anthropic, APIStatusError

MODEL_CLAUDE = "claude-sonnet-5"
TOP_K = 3
MAX_TOKENS = 1024
MAX_RETRIES = 5

SYSTEM_PROMPT = (
    "You are a fact-checking assistant. For every news claim the user gives you, "
    "ALWAYS use web_search to find corroborating or contradicting sources before "
    "answering — never rely only on your own knowledge. Then give a verdict with "
    "a confidence level (high/medium/low), and list the sources you found. "
    "If the evidence is unclear or insufficient, say so explicitly."
)

TOOLS = [
    {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}
]

def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Please set the ANTHROPIC_API_KEY environment variable.")
        sys.exit(1)

    client = Anthropic()
    history = []

    print("\n🤖 Ready. Let's investigate the real news...🕵️.")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            user_message = input("You: ").strip()
        except(EOFError, KeyboardInterrupt):
            print("See you!")
            break

        if user_message.lower() == "exit":
            print("See you!")
            break
        if not user_message:
            continue

        history.append({"role": "user", "content": user_message})

        print("Claude: ", end="", flush=True)
        complete_answer = ""

        for tried in range(1, MAX_RETRIES + 1):
            try:
                with client.messages.stream(
                        model=MODEL_CLAUDE,
                        max_tokens=MAX_TOKENS,
                        system=SYSTEM_PROMPT,
                        tools=TOOLS,
                        messages=history,
                ) as stream:
                    for texto in stream.text_stream:
                        print(texto, end="", flush=True)
                        complete_answer += texto
                    mensaje_final = stream.get_final_message()  # <-- añade esto
                break
            except APIStatusError as e:
                if e.status_code == 529 and tried < MAX_RETRIES:
                    wait = 2 ** tried
                    print(f"\n⚠️  Servers overloaded, retrying in {wait}s "
                          f"(attempt {tried}/{MAX_RETRIES})...")
                    time.sleep(wait)
                    complete_answer = ""
                else:
                    raise

        print("\n")
        fuentes_vistas = set()
        for block in mensaje_final.content:
            if block.type == "text" and getattr(block, "citations", None):
                for cita in block.citations:
                    if cita.url not in fuentes_vistas:
                        fuentes_vistas.add(cita.url)
                        print(f"   📎 {cita.title} — {cita.url}")

        history.append({"role": "assistant", "content": mensaje_final.content})
        print("\n")

if __name__ == "__main__":
        main()