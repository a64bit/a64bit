# /// script
# requires-python = ">=3.10"
# dependencies = ["jinja2==3.1.6", "pygments==2.19.2"]
# ///
"""Render a64bit/__init__.py as a Neovim window: uv run scripts/generate_header.py"""

from base64 import b64encode
from math import ceil
from pathlib import Path
from xml.etree import ElementTree

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from pygments.lexers import PythonLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, String

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PROFILE = ROOT / "a64bit" / "__init__.py"

# JetBrains Mono's character advance is 0.6 em.
FONT_SIZE = 18
CELL = FONT_SIZE * 0.6
LINE_HEIGHT = 22
CODE_X = 62

COLORS = {
    Comment: "#928374",
    Keyword: "#fb4934",
    Name.Decorator: "#d3869b",
    Name.Builtin: "#8ec07c",
    Name.Class: "#fabd2f",
    Name.Function: "#fabd2f",
    Name.Namespace: "#ebdbb2",
    Name: "#83a598",
    Number: "#d3869b",
    Operator: "#fe8019",
    String: "#b8bb26",
}


def highlight(source: str) -> list[list[tuple[str, str]]]:
    """Lex the whole file so multiline strings retain their highlighting."""
    lines = [[]]
    for token, text in PythonLexer(ensurenl=False, stripnl=False).get_tokens(source):
        color = next((c for kind, c in COLORS.items() if token in kind), "#ebdbb2")
        for i, part in enumerate(text.split("\n")):
            if i:
                lines.append([])
            if not part:
                continue
            line = lines[-1]
            if line and line[-1][0] == color:
                part = line.pop()[1] + part
            line.append((color, part))
    # The final character is drawn in reverse video under the block cursor.
    color, tail = lines[-1].pop()
    if len(tail) > 1:
        lines[-1].append((color, tail[:-1]))
    lines[-1].append(("#1d2021", tail[-1]))
    return lines


def main() -> None:
    source = PROFILE.read_text(encoding="utf-8").expandtabs(4).rstrip()
    if not source:
        raise ValueError(f"{PROFILE} is empty")
    lines = source.splitlines()
    column = len(lines[-1])
    content_width = CODE_X + CELL * max(map(len, lines))
    width = max(664, ceil(content_width) + 24)
    buffer_height = LINE_HEIGHT * len(lines)
    # On narrow screens use the spare right margin and the trailing '~' row.
    zoom = min((width - 12) / content_width, 1 + LINE_HEIGHT / buffer_height)

    template = Environment(
        loader=FileSystemLoader(ROOT / "scripts"),
        autoescape=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    ).get_template("header.template.svg")
    logo = ElementTree.parse(ASSETS / "icons/python.svg").getroot()
    svg = template.render(
        filename=PROFILE.name,
        filepath=PROFILE.relative_to(ROOT).as_posix(),
        source=source,
        lines=highlight(source),
        width=width,
        height=40 + buffer_height + LINE_HEIGHT + 8 + 32,
        zoom=round(zoom, 3),
        code_x=CODE_X,
        font_size=FONT_SIZE,
        line_height=LINE_HEIGHT,
        cursor_x=round(CODE_X + CELL * (column - 1), 1),
        column=column,
        logo=logo,
        font=b64encode((ASSETS / "JetBrainsMono-Medium.woff2").read_bytes()).decode(),
    )
    ElementTree.fromstring(svg)
    (ASSETS / "header.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
