"""Check a text and attach the closest letter to every flag."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import cache
from importlib.resources import files

from .read import looks_like_html, page_text, plain, sentences
from .rules import KINDS, Hit, Kind, check

FTC_CASE = "https://www.ftc.gov/news-events/news/press-releases/2025/07/ftc-takes-action-against-telemedicine-firm-nextmed-over-charges-it-used-misleading-prices-fake"


@cache
def precedents() -> dict:
    return json.loads((files("claimcheck") / "letters.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Precedent:
    date: str
    url: str
    quote: str | None  # FDA's quote, when the repo holds one close to the sentence
    letters: int  # how many of the letters read quoted this kind of wording


@dataclass(frozen=True)
class Flag:
    sentence: str
    hit: Hit
    kind: Kind
    precedent: Precedent | None


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{3,}", plain(s))} - {"the", "and", "for", "with", "our", "your", "you", "are", "that", "this", "from"}


def nearest(sentence: str, hit: Hit) -> Precedent | None:
    d = precedents()
    links = d["rules"].get(hit.rule)
    if not links:
        return None
    mine = words(sentence)
    best, score = None, 0.0
    for q in d["quotes"]:
        if q["rule"] == hit.rule:
            theirs = words(q["text"])
            s = len(mine & theirs) / len(mine | theirs)
            if s > score:
                best, score = q, s
    if best and score >= 0.2:
        return Precedent(best["date"], best["url"], best["text"], links["count"])
    date, url = links["newest"][0]
    return Precedent(date, url, None, links["count"])


def review(text: str) -> tuple[list[str], list[Flag]]:
    if looks_like_html(text):
        text = page_text(text)
    lines = sentences(text)
    return lines, [Flag(s, h, KINDS[h.kind], nearest(s, h)) for s in lines for h in check(s)]
