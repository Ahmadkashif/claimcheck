# claimcheck: spec

**User.** The person who writes or signs off adverts, web pages and posts for a weight-loss clinic that offers compounded GLP-1 medicines.

**Core idea.** Read each sentence and flag the ones that make the same kind of claim that FDA has quoted in its warning letters. Show the letter, and suggest a safer way to say it.

A match is not a finding that a claim is illegal. This is not legal advice.

## Acceptance criteria

1. **Claim types come from the regulators.** Each type is one that FDA or FTC has published, with the page and the date it was read.
2. **Flags by type.** Given text, a web page file or a web page's saved HTML, each flagged sentence shows its claim type, the words that triggered it and a safer wording.
3. **Shows a precedent.** Each flag for an FDA type comes with the closest matching letter: its date, its fda.gov link, and a short quote where the repo holds one.
4. **Does not flag the honest version.** "Compounded semaglutide is not FDA-approved" and similar plain disclosures pass.
5. **Handles real page text.** Curly quotes, trademark signs, line breaks, menus, scripts and lists do not break it. Hidden text is not read as copy.
6. **Measured on later letters.** Rules are written from earlier letters only, frozen, then scored on claims quoted in letters issued from June 2026 on, next to a keyword list. False flags are counted on plain health-information text.

## Out of scope

Deciding whether a claim is legal, reading images or video, claims about other medicines, state rules, and rewriting whole pages. No model is used.
