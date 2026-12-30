"""Score the frozen rules on claims FDA quoted in later letters, and on text that should not be flagged.

    python scripts/study.py dev|test      needs data/ from scripts/fetch.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from claimcheck.read import page_text, plain, sentences  # noqa: E402
from claimcheck.rules import check  # noqa: E402
from quotes import SPLIT, letters, misleading, quoted  # noqa: E402

SHORT = ("same active ingredient", "generic", "fda-approved", "fda approved", "clinically proven")
BROAD = ("ozempic", "wegovy", "mounjaro", "zepbound", "semaglutide", "tirzepatide", "glp-1", "compounded", "fda", "generic", "clinically", "same")
METHODS = {
    "claimcheck": lambda s: bool(check(s)),
    "five phrases": lambda s: any(w in plain(s) for w in SHORT),
    "any drug, brand or FDA word": lambda s: any(w in plain(s) for w in BROAD),
}


def fda_sentences(split: str) -> list[str]:
    """FDA's own sentences about compounded drugs, with nothing quoted in them. They use the same words but claim nothing."""
    out = {}
    for d, _, _, lines in letters():
        if (d[:6] >= SPLIT) == (split == "test"):
            for x in lines:
                if not quoted(x) and "“" not in x and "”" not in x:
                    out.update({plain(s): s for s in sentences(x) if re.search(r"compounded|semaglutide|tirzepatide|FDA-approved", s)})
    return list(out.values())


def main(split: str) -> None:
    c = misleading(split)
    same_page = {}
    for x in c:
        same_page.setdefault(plain(x["quote"]), x)
    pages = sorted((ROOT / "data" / ("plain" if split == "dev" else "plain_test")).glob("*.html"))
    health = list(dict.fromkeys(s for f in pages for s in sentences(page_text(f.read_text(errors="replace")))))
    own = fda_sentences(split)
    out = {"split": split, "letters": len({x["url"] for x in c}), "claims": len(c), "different claims": len(same_page),
           "health pages": [f.stem for f in pages], "health sentences": len(health), "FDA sentences": len(own), "methods": {}}
    for name, f in METHODS.items():
        hit = [any(f(s) for s in sentences(x["quote"])) for x in c]
        out["methods"][name] = {
            "claims flagged": sum(hit),
            "different claims flagged": sum(any(f(s) for s in sentences(x["quote"])) for x in same_page.values()),
            "letters with a flag": len({x["url"] for x, h in zip(c, hit) if h}),
            "health sentences flagged": sum(map(f, health)),
            "FDA sentences flagged": sum(map(f, own)),
        }
    (ROOT / "study").mkdir(exist_ok=True)
    (ROOT / "study" / f"{split}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if "-v" in sys.argv:
        for q, x in same_page.items():
            if not any(check(s) for s in sentences(x["quote"])):
                print("MISSED", x["quote"][:260])
        for s in own + health:
            if check(s):
                print("FALSE ", [h.rule for h in check(s)], s[:200])


if __name__ == "__main__":
    main(sys.argv[1])
