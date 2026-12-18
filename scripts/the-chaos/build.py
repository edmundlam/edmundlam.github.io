"""Builds public/the-chaos-english-pronunciation/index.html from template.html.

Run from anywhere: python3 scripts/the-chaos/build.py

words.json holds the 772 italic words (from the handoff). lines.json holds the
274 poem lines, each a list of plain-text strings, [word index, text as
printed] pairs, and {"b": letters} for the letters the poem sets in bold. The poem is written out as static HTML so crawlers and
link previews see it without running JavaScript.
"""
import json
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parents[1] / "public" / "the-chaos-english-pronunciation" / "index.html"
PANEL_FIELDS = ("word", "line", "ipa", "say", "origin", "since", "meaning", "source", "url")


CENTURY = re.compile(r"\b(\d{1,2})(?:(?:st|nd|rd|th) century|c\.)")


def era(since):
    if since == "Old English" or since.startswith("before the "):
        return "var(--oe)"
    if since == "Middle English":
        return "var(--me)"
    century = CENTURY.search(since)
    if century:
        return "var(--me)" if int(century.group(1)) <= 15 else "var(--modern)"
    m = re.search(r"\d{3,4}", since)
    if not m:
        return "var(--name)"
    year = int(m.group())
    return "var(--oe)" if year < 1100 else "var(--me)" if year < 1500 else "var(--modern)"


def short_date(since):
    """Shortens Merriam-Webster's wording for the label under each word; the panel keeps it in full."""
    since = re.sub(r"^before the (\d+\w\w) century$", r"pre-\1 c.", since)
    since = re.sub(r"^(\d+\w\w) century$", r"\1 c.", since)
    return since.replace("circa ", "c. ")


def rich(text):
    """Escapes text and turns the data's *markdown italics* into <em>."""
    parts = [escape(p) for p in text.split("*")]
    return "".join(p if i % 2 == 0 else f"<em>{p}</em>" for i, p in enumerate(parts))


def word_button(i, shown, w):
    return (
        f'<button type="button" class="w" data-i="{i}" aria-pressed="false" style="--era:{era(w["since"])}">'
        f'<b>{escape(shown)}</b><small class="say">{rich(w["say"])}</small>'
        f'<small class="date">{rich(short_date(w["since"]))}</small></button>'
    )


def line_html(tokens, words):
    out, prev = [], None
    for tok in tokens:
        if isinstance(tok, list):
            if prev is not None:
                out.append(prev)
            prev = word_button(tok[0], tok[1], words[tok[0]])
            continue
        if isinstance(tok, dict):
            if prev is not None:
                out.append(prev)
                prev = None
            out.append(f"<b>{escape(tok['b'])}</b>")
            continue
        # Punctuation straight after a word must not wrap onto the next line alone.
        glued = re.match(r"[^\s\w]+", tok)
        if prev is not None:
            out.append(f'<span class="nw">{prev}{escape(glued.group())}</span>' if glued else prev)
            if glued:
                tok = tok[glued.end():]
            prev = None
        out.append(escape(tok))
    if prev is not None:
        out.append(prev)
    return "".join(out)


def poem_html(lines, words):
    stanzas = []
    for first in range(1, len(lines) + 1, 4):
        last = min(first + 3, len(lines))
        rows = "".join(
            f'<div class="line"><span class="n">{n}</span><div class="text">{line_html(lines[n - 1], words)}</div></div>'
            for n in range(first, last + 1)
        )
        stanzas.append(f'<section class="stanza">{rows}</section>')
    return "\n".join(stanzas)


def main():
    words = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
    lines = json.loads((HERE / "lines.json").read_text(encoding="utf-8"))
    panel = [{k: w[k] for k in PANEL_FIELDS} for w in words]
    panel_js = json.dumps(panel, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = page.replace("<!--POEM-->", poem_html(lines, words)).replace("/*WORDS*/[]", panel_js)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(HERE.parents[1])}")


if __name__ == "__main__":
    main()
