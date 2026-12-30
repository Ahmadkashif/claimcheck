"""Turn the downloaded letters into claims: each passage FDA quoted from a website, with what FDA said about it."""
import html
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SPLIT = "202606"  # letters issued from June 2026 on are held out


def text(page: str) -> list[str]:
    a = re.search(r"<article.*?</article>", page, re.S)[0]
    a = re.sub(r"<(script|style|sup).*?</\1>", "", a, flags=re.S)
    a = re.sub(r"</?(p|div|li|ul|ol|br|h\d|tr|td|dd|dt)\b[^>]*>", "\n", a)
    a = html.unescape(re.sub(r"<[^>]+>", "", a)).replace("\xa0", " ")
    lines = [re.sub(r"\s+", " ", x).strip() for x in a.split("\n")]
    lines = [x for x in lines if x]
    at = [i for i, x in enumerate(lines) if x.upper().startswith("WARNING LETTER")]
    return lines[at[-1] + 1:] if at else lines


def letters():
    """(issued as YYYYMMDD, url, subject, lines), oldest first."""
    for r in sorted(json.loads((DATA / "index.json").read_text()), key=lambda r: (r["issued"][-4:], r["issued"])):
        f = DATA / "letters" / (r["url"].rstrip("/").rsplit("/", 1)[1] + ".html")
        if f.exists():
            m, d, y = r["issued"].split("/")
            yield y + m + d, r["url"], r["subject"], text(f.read_text())


def quoted(line: str) -> list[str]:
    return [q.strip() for q in re.findall(r"“((?:[^“”]|“[^”]*”)*)”", line)]


def claims(split: str = "dev"):
    """Each bullet of claims with FDA's next paragraph, which says why it objected."""
    for d, url, subject, lines in letters():
        if (d[:6] >= SPLIT) != (split == "test"):
            continue
        for i, x in enumerate(lines):
            told = d[:6] >= SPLIT and re.match(r"^(?:\d+\.\s|Your website )[^“]*\b(?:claim|stat|represent|advertis|say|promot|describ)\w*\b[^“]*“", x)
            if told and not re.search(r"\b(?:logo|pictured)\b", told[0]):
                # From June 2026 the claim and FDA's answer share one numbered paragraph. The claim ends where FDA's next sentence starts.
                end = re.search(r"”[.,]?\s+(?=[A-Z])|[.]\s+(?=[A-Z][^”]*(?:“|$))", x[told.end():])
                stop = told.end() + end.start() + 1 if end else len(x)
                for q in quoted(x[:stop]):
                    yield {"date": d, "url": url, "subject": subject, "quote": q, "why": "false or misleading: " + x[stop:]}
            if not re.match(r"^[•·\-–o]?\s*“", x):
                continue
            why = next((y for y in lines[i + 1:] if not re.match(r"^[•·\-–o]?\s*“", y) and len(y) > 60), "")
            for q in quoted(x):
                yield {"date": d, "url": url, "subject": subject, "quote": q, "why": why}


def misleading(split: str = "dev") -> list[dict]:
    """Only the claims FDA called false or misleading. A quote repeated in one letter counts once."""
    seen, out = set(), []
    for c in claims(split):
        k = (c["url"], c["quote"].lower())
        if re.search(r"false or misleading|false and misleading|impl(?:y|ies)|claims? represents?", c["why"]) and k not in seen:
            seen.add(k)
            out.append(c)
    return out
