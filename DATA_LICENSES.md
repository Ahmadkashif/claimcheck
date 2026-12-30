# Data licences

The MIT licence in `LICENSE` covers the code. All pages were read or fetched on 2026-12-31.

## FDA warning letters

- https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/compliance-actions-and-activities/warning-letters
- Terms, from https://www.fda.gov/about-fda/about-website/website-policies: unless noted, text and graphics on the site "are not copyrighted". "They are in the public domain and may be republished, reprinted and otherwise used freely by anyone", and permission from FDA is not needed.
- Source: U.S. Food and Drug Administration.
- Fetched with `scripts/fetch.py`: the search table on that page for "semaglutide" and "tirzepatide", then each of the 187 letters once, 30 seconds apart.
- In this repo: at most 40 short quotes, each with its date and link, plus dates, links and counts (`src/claimcheck/letters.json`). Quotes that named a product, company or person were left out. The letters themselves are not here.

## FDA page for telehealth companies

- https://www.fda.gov/drugs/human-drug-compounding/fda-telehealth-companies-what-know-when-promoting-compounded-drugs (content current as of 2026-12-15). Same terms. Used for the claim types, in our own words.

## FTC

- Endorsement guides, 16 CFR 255.2, read at https://www.law.cornell.edu/cfr/text/16/255.2
- A 2025 case about average weight loss claims: https://www.ftc.gov/news-events/news/press-releases/2025/07/ftc-takes-action-against-telemedicine-firm-nextmed-over-charges-it-used-misleading-prices-fake
- Linked and described in our own words. Nothing copied.

## NIDDK and MedlinePlus health pages

- 15 pages, listed in `scripts/fetch.py`, used only to count false flags. Not in this repo.
- NIDDK (https://www.niddk.nih.gov/copyright): "The majority of information on this site is copyright free and can be freely downloaded and reproduced."
- MedlinePlus (https://medlineplus.gov/about/using/usingcontent/): summaries on health topic pages are listed as not copyrighted.

## Made up

`src/claimcheck/advert.html` is an advert for a clinic that does not exist.
