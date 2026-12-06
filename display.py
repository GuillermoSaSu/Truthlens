"""Everything shown in the terminal."""

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from fact_checker import is_trusted_source

console = Console()

# How each value is shown: (label, colour)
VERDICT_STYLES = {
    "true": ("✅ TRUE", "bold green"),
    "mostly_true": ("🟢 MOSTLY TRUE", "green"),
    "mixed": ("🟡 MIXED", "yellow"),
    "mostly_false": ("🟠 MOSTLY FALSE", "dark_orange"),
    "false": ("❌ FALSE", "bold red"),
    "unverifiable": ("❔ UNVERIFIABLE", "bold magenta"),
}
CONFIDENCE_STYLES = {
    "high": ("●●● high", "green"),
    "medium": ("●●○ medium", "yellow"),
    "low": ("●○○ low", "red"),
}
STANCE_STYLES = {
    "supports": ("supports", "green"),
    "contradicts": ("contradicts", "red"),
    "context": ("context", "dim"),
}


def show_search(query):
    console.print(f"   🔎 [dim]Searching:[/dim] {query}")


def show_retry(wait, attempt, max_attempts):
    console.print(f"[yellow]⚠️  Servers overloaded, retrying in {wait}s "
                  f"(attempt {attempt}/{max_attempts})...[/yellow]")


def show_warning(text):
    console.print(f"[yellow]⚠️  {text}[/yellow]")


def show_raw_answer(message):
    """Fallback when the answer couldn't be read as a verdict."""
    if message.stop_reason == "max_tokens":
        show_warning("The answer was cut off because it reached MAX_TOKENS. "
                     "Raise MAX_TOKENS in config.py.")
    else:
        show_warning(f"Couldn't read a verdict "
                     f"(stop reason: {message.stop_reason}).")
    raw = "".join(b.text for b in message.content if b.type == "text")
    if raw:
        console.print(raw)


def render_verdict(data):
    label, style = VERDICT_STYLES.get(data["verdict"], (data["verdict"], "bold"))
    conf_label, conf_style = CONFIDENCE_STYLES.get(
        data["confidence"], (data["confidence"], ""))

    header = Text.assemble(
        (label, style), "    Confidence: ", (conf_label, conf_style))

    parts = [header, Text(""), Text(data["summary"])]

    if data["sources"]:
        table = Table(box=box.SIMPLE, show_header=True, header_style="bold",
                      expand=True, padding=(0, 1))
        table.add_column("", width=11)
        table.add_column("Source", ratio=1)
        for source in data["sources"]:
            stance, stance_style = STANCE_STYLES.get(
                source["stance"], (source["stance"], ""))
            title = Text(source["title"], style="bold")
            if is_trusted_source(source["url"]):
                title.append("  ✔ fact-checker", style="bold green")
            table.add_row(
                Text(stance, style=stance_style),
                Text.assemble(title, "\n",
                              (source["url"], f"link {source['url']} cyan")),
            )
        parts += [Text(""), table]
    else:
        parts += [Text(""), Text("No sources found.", style="dim italic")]

    console.print(Panel(Group(*parts), title="🔍 Truthlens verdict",
                        title_align="left", border_style=style.split()[-1],
                        padding=(1, 2)))
