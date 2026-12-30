"""Turn a web page or plain text into the sentences a visitor would read."""
from __future__ import annotations

import re
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "template", "svg", "head"}
INLINE = {"a", "abbr", "b", "bdi", "cite", "code", "em", "font", "i", "mark", "q", "s", "small", "span", "strong", "sub", "sup", "u", "wbr"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
STOPS = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]*[A-Z0-9$])")
SHORT = re.compile(r"(?:\b(?:U\.S|e\.g|i\.e|vs|Dr|Mr|Mrs|Ms|St|No|Inc|Co|Ltd|approx|[A-Z])\.)$")


class _Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.open: list[tuple[str, bool]] = []

    def hidden(self) -> bool:
        return any(h for _, h in self.open)

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag not in INLINE:
            self.out.append("\n")
        if tag == "img" and a.get("alt") and not self.hidden():
            self.out.append(a["alt"] + "\n")
        if tag in VOID:
            return
        style = a.get("style", "").replace(" ", "").lower()
        self.open.append((tag, tag in SKIP or "hidden" in a or "display:none" in style or "visibility:hidden" in style))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag not in INLINE:
            self.out.append("\n")
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                del self.open[i:]
                break

    def handle_data(self, data):
        if not self.hidden():
            self.out.append(re.sub(r"\s+", " ", data))


def page_text(source: str) -> str:
    p = _Page()
    p.feed(source)
    p.close()
    return "".join(p.out)


def sentences(text: str) -> list[str]:
    """Every line is its own block. Inside a line, split at the end of a sentence."""
    found = []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip(" \t•·*|")
        part = ""
        for piece in STOPS.split(line):
            part = f"{part} {piece}".strip()
            if not SHORT.search(part):
                found.append(part)
                part = ""
        if part:
            found.append(part)
    return [s for s in found if re.search(r"[A-Za-z]{2}", s)]


def looks_like_html(text: str) -> bool:
    return bool(re.search(r"<(!doctype|html|body|div|p|h1|section|main)\b", text[:20000], re.I))


def plain(s: str) -> str:
    """Lower case, straight quotes, no trademark signs, so that rules can be written simply."""
    s = s.translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-", 0x2011: "-", 0x2010: "-", 0xA0: " ", 0xAE: None, 0x2122: None, 0xAD: None, 0x200B: None})
    s = re.sub(r"\((?:r|tm)\)", "", s, flags=re.I)
    return re.sub(r"\s+", " ", s).strip().lower()
