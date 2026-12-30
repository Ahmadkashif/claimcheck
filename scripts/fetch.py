"""Download FDA warning letters that mention semaglutide or tirzepatide into data/ (git-ignored).

Uses the search table on FDA's own warning letters page, then opens each letter once, 30 seconds apart,
which is the delay FDA's robots.txt asks for. Stops at the first refusal. Safe to run again: it skips what it has.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SITE = "https://www.fda.gov"
BASE = "inspections-compliance-enforcement-and-criminal-investigations/compliance-actions-and-activities/warning-letters"
PLAIN = {  # ordinary health pages, for counting false flags. "plain" was used while writing the rules, "plain_test" was not
    "plain": ["https://www.niddk.nih.gov/health-information/weight-management/prescription-medications-treat-overweight-obesity",
              "https://www.niddk.nih.gov/health-information/weight-management/choosing-a-safe-successful-weight-loss-program",
              "https://www.niddk.nih.gov/health-information/weight-management/adult-overweight-obesity/treatment",
              "https://www.niddk.nih.gov/health-information/diabetes/overview/insulin-medicines-treatments",
              "https://medlineplus.gov/weightcontrol.html", "https://medlineplus.gov/obesity.html", "https://medlineplus.gov/diabetesmedicines.html"],
    "plain_test": ["https://www.niddk.nih.gov/health-information/weight-management/bariatric-surgery/types",
                   "https://www.niddk.nih.gov/health-information/weight-management/myths-nutrition-physical-activity",
                   "https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-2-diabetes",
                   "https://www.niddk.nih.gov/health-information/weight-management/adult-overweight-obesity/health-risks",
                   "https://medlineplus.gov/weightlosssurgery.html", "https://medlineplus.gov/diabetestype2.html",
                   "https://medlineplus.gov/obesityinchildren.html", "https://medlineplus.gov/dietarysupplements.html"],
}
last = 0.0


def get(url: str) -> str:
    global last
    time.sleep(max(0, last + 30 - time.time()))
    last = time.time()
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "claimcheck-research/0.1"}), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def listing(word: str) -> list[dict]:
    rows, start = [], 0
    while True:
        q = {"_drupal_ajax": 1, "_wrapper_format": "drupal_ajax", "pager_element": 0, "view_args": "", "view_base_path": BASE + "/datatables-data",
             "view_display_id": "warning_letter_solr_block", "view_name": "warning_letter_solr_index", "view_path": "/" + BASE,
             "search_api_fulltext": word, "draw": 1, "start": start, "length": 100}
        d = json.loads(get(f"{SITE}/datatables/views/ajax?{urllib.parse.urlencode(q)}"))
        for r in d["data"]:
            text = [html.unescape(re.sub(r"<[^>]+>", "", str(c))).strip() for c in r]
            link = re.search(r'href="([^"]+)"', str(r[2]))
            if link:
                rows.append({"posted": text[0], "issued": text[1], "company": text[2], "office": text[3], "subject": text[4], "url": urllib.parse.urljoin(SITE, link[1])})
        start += 100
        if start >= int(d["recordsFiltered"]) or not d["data"]:
            return rows


def main() -> None:
    (DATA / "letters").mkdir(parents=True, exist_ok=True)
    index = DATA / "index.json"
    if not index.exists():
        seen = {r["url"]: r for w in ("semaglutide", "tirzepatide") for r in listing(w)}
        index.write_text(json.dumps(list(seen.values()), indent=1))
    for folder, urls in PLAIN.items():
        (DATA / folder).mkdir(exist_ok=True)
        for u in urls:
            f = DATA / folder / (u.rsplit("/", 1)[1].removesuffix(".html") + ".html")
            if not f.exists():
                f.write_text(get(u))
    rows = json.loads(index.read_text())
    print(len(rows), "letters listed", flush=True)
    if "--list" in sys.argv:
        return
    for r in sorted(rows, key=lambda r: (r["issued"][-4:], r["issued"])):
        f = DATA / "letters" / (r["url"].rstrip("/").rsplit("/", 1)[1] + ".html")
        if not f.exists():
            page = get(r["url"])
            if "WARNING LETTER" not in page.upper() or "</article>" not in page:
                sys.exit(f"stopped: {r['url']} did not return a letter")
            f.write_text(page)
    print("done", flush=True)


if __name__ == "__main__":
    main()
