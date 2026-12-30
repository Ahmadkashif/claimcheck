"""Write src/claimcheck/letters.json: letter dates and links for each rule, and a few short quotes.

Quotes are kept only when they name no product, company or person. At most 40.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from claimcheck.read import plain, sentences  # noqa: E402
from claimcheck.rules import BRAND, check  # noqa: E402
from quotes import DATA, misleading  # noqa: E402

COMMON = {"the", "and", "health", "medical", "wellness", "clinic", "weight", "loss", "care", "inc", "llc", "dba", "rx", "group", "center", "solutions", "studio", "body", "good",
          "together", "with", "life", "men", "online", "direct", "med", "meds", "glp", "slim", "pharmacy", "doctor", "personal", "corp", "company", "services", "medicine"}

rows = json.loads((DATA / "index.json").read_text())
names = {w for r in rows for w in re.findall(r"[a-z]{3,}", r["company"].lower())} - COMMON
c = misleading("dev") + misleading("test")
links, quotes = defaultdict(set), defaultdict(dict)
for x in sorted(c, key=lambda x: x["date"], reverse=True):
    whole = plain(x["quote"])
    for s in sentences(x["quote"]):
        for h in check(s):
            if h.kind == "results":  # FDA quoted these for other reasons, so the FTC case is the source shown
                continue
            links[h.rule].add((x["date"], x["url"]))
            w = set(re.findall(r"[a-z]{3,}", whole))
            clean = not re.search(BRAND, whole) and not w & names and "[" not in whole and "…" not in whole and ". . ." not in whole
            if clean and 3 <= len(whole.split()) <= 30 and s.strip(" .") == re.sub(r"\s+", " ", x["quote"]).strip(" ."):
                quotes[h.rule].setdefault(whole, {"rule": h.rule, "date": x["date"], "url": x["url"], "text": x["quote"]})
picked, i = [], 0
while len(picked) < 40 and any(len(q) > i for q in quotes.values()):  # one per rule in turn
    picked += [list(q.values())[i] for q in quotes.values() if len(q) > i][:40 - len(picked)]
    i += 1
out = {"read": len({x["url"] for x in c}), "rules": {k: {"count": len({u for _, u in v}), "newest": sorted(v, reverse=True)[:5]} for k, v in sorted(links.items())}, "quotes": picked}
(ROOT / "src/claimcheck/letters.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print({k: v["count"] for k, v in out["rules"].items()})
for q in picked:
    print(q["rule"], "|", q["text"])
