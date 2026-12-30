# claimcheck

Clinics that sell compounded weight-loss medicine often write lines like "same active ingredient as the famous brand", and FDA has sent warning letters over that wording. claimcheck reads an advert or web page, marks the sentences that match claims FDA has quoted, links the letter and suggests a safer line.

**A match is not a finding that a claim is illegal, and no match does not mean a page is fine. This is not legal advice.**

It is a list of wording patterns. No model is used.

![An advert for a made-up clinic with the checker's marks beside it](demo/screenshot.png)

## Quick start

```sh
uv run claimcheck demo                 # a made-up clinic's advert, about a second, writes demo/index.html
uv run claimcheck check page.html      # your own page, .html or .txt
uv run claimcheck check page.html --fail --json   # for a build step
```

```
"It comes from an FDA-licensed pharmacy."
  Leans on the pharmacy's status  [fda-licensed pharmacy]
    FDA letter   2026-06-08  https://www.fda.gov/...
    safer        Our medicines are prepared by [pharmacy name], a pharmacy licensed by the state of [state].
```

## What it looks for

Six types come from FDA's page for telehealth companies. The last comes from FTC's endorsement guides.

1. Says it is the same as an approved drug
2. Says or hints that FDA approved it
3. Says it is clinically proven
4. Leans on the pharmacy's status
5. Hints that you make the drug
6. Says it is made in the U.S.
7. Promises a result

Plain disclosures such as "Compounded semaglutide is not FDA-approved" pass.

## Measured results

I read the FDA warning letters that mention semaglutide or tirzepatide: 187 on 2026-12-31. The rules were written from letters sent before June 2026, then frozen, and scored on claims quoted in later letters. In those letters FDA had moved on to newer wording, so this is a fair test of what the rules miss.

| Checker | Quoted claims flagged | FDA's own sentences flagged (should be 0) | Health page sentences flagged (should be 0) |
|---|---|---|---|
| **claimcheck** | **73 of 86 (85%)** | 8 of 89 | 3 of 1,102 |
| Five phrases, such as "clinically proven" | 39 of 86 (45%) | 14 of 89 | 0 of 1,102 |
| Any drug, brand or FDA word | 80 of 86 (93%) | 89 of 89 | 5 of 1,102 |

- On the letters the rules were written from, it flagged 195 of 201. The 85% is the number to trust.
- It misses about a quarter of the newest kind, claims that lean on the pharmacy's status: 20 of 27 flagged. Examples it missed are "FDA-registered, U.S.-based compounding pharmacies" and "proven outcomes". I left the rules as they were tested.
- "FDA's own sentences" are lines FDA wrote about compounded drugs in the same letters. They use the same words but claim nothing, so they are a hard test for false flags.
- The health pages are from NIDDK and MedlinePlus. They rarely mention these drugs, so that column is an easy test.
- **Not measured:** how often it flags a fine sentence on a real clinic's page. That needs somebody to judge real pages.

The reader that pulls quotes out of the letters had to be changed after the freeze, because the later letters use another layout and the first reader found no quotes in them. The rules did not change. `study/method.sha256` keeps the record.

## Limits

- It assumes you sell compounded medicine. If you sell the approved brand, some marks will not apply to you.
- Words only. It does not see logos on vials or before-and-after photos, and FDA has objected to the first of those often.
- English only, and only this group of medicines.
- A letter link shows that FDA quoted similar wording. It does not mean your case is the same.
- One June to November letter with an unusual layout was not read, so its claims are not in the test.
- The safer lines are our suggestions, not FDA's. Fill in the brackets with facts, and have counsel read the page.

## Reproduce

```sh
uv run python scripts/fetch.py        # about 100 minutes: one request every 30 seconds, as FDA's site asks
uv run python scripts/study.py dev && uv run python scripts/study.py test
uv run python scripts/build_index.py
uv run pytest
```

Letters posted since then will change the counts. Sources and terms: [DATA_LICENSES.md](DATA_LICENSES.md). The code is MIT.
