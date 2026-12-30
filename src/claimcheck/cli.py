"""Command line: `claimcheck check PAGE` and `claimcheck demo`."""
from __future__ import annotations

import argparse
import json
import sys
import textwrap
from importlib.resources import files
from pathlib import Path

from .core import FTC_CASE, Flag, review

NOTE = "A match is not a finding that a claim is illegal, and no match does not mean a page is fine. This is not legal advice."


def day(d: str) -> str:
    return f"{d[:4]}-{d[4:6]}-{d[6:]}"


def show(flags: list[Flag], total: int) -> str:
    out, last = [], None
    for f in flags:
        if f.sentence != last:
            out += ["", f'"{textwrap.shorten(f.sentence, 220)}"']
            last = f.sentence
        out.append(f"  {f.kind.name}  [{f.hit.words}]")
        p = f.precedent
        if p:
            out.append(f"    FDA letter   {day(p.date)}  {p.url}")
            if p.quote:
                out.append(f'    FDA quoted   "{p.quote}"')
            out.append(f"    seen in      {p.letters} letter{'s' * (p.letters != 1)}")
        else:
            out.append(f"    source       {f.kind.source if f.kind.key != 'results' else FTC_CASE}")
        out.append(f"    safer        {f.kind.fix}")
    n = len({f.sentence for f in flags})
    return "\n".join([f"{n} of {total} sentences flagged", *out, "", NOTE])


def as_json(flags: list[Flag], total: int) -> str:
    return json.dumps({"sentences": total, "note": NOTE, "flags": [
        {"sentence": f.sentence, "type": f.kind.key, "words": f.hit.words, "why": f.kind.why, "safer": f.kind.fix, "source": f.kind.source,
         "letter": None if not f.precedent else {"date": day(f.precedent.date), "url": f.precedent.url, "quote": f.precedent.quote, "letters": f.precedent.letters}}
        for f in flags]}, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="claimcheck", description="Flag advert sentences that match claims FDA has quoted in warning letters.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check a text file or a saved web page")
    c.add_argument("page", help="a .txt, .md or .html file, or - to read from standard input")
    c.add_argument("--json", action="store_true")
    c.add_argument("--fail", action="store_true", help="exit 1 when anything is flagged, for use in a build")
    d = sub.add_parser("demo", help="check a made-up clinic's advert and write demo/index.html")
    d.add_argument("--out", type=Path, default=Path("demo/index.html"))
    a = ap.parse_args(argv)
    try:
        if a.cmd == "demo":
            from .page import render
            text = (files("claimcheck") / "advert.html").read_text(encoding="utf-8")
            lines, flags = review(text)
            print("An advert for a made-up clinic\n\n" + show(flags, len(lines)))
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(render(), encoding="utf-8")
            print(f"\nPage: {a.out.resolve()}")
            return 0
        raw = sys.stdin.buffer.read() if a.page == "-" else Path(a.page).read_bytes()
        if b"\0" in raw[:4096]:
            raise ValueError("this looks like a binary file. Save the page as text or HTML first")
        lines, flags = review(raw.decode("utf-8-sig", "replace"))
        if not lines:
            raise ValueError("no sentences found in this file")
        print(as_json(flags, len(lines)) if a.json else show(flags, len(lines)))
        return 1 if a.fail and flags else 0
    except (OSError, ValueError) as e:
        print(f"claimcheck: {e}", file=sys.stderr)
        return 2
