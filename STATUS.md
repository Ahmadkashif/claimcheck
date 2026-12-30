# Status: done

- Tests: `36 passed` (`uv run pytest`, from a clean copy)
- Demo: `uv run claimcheck demo`, about a second, offline, writes `demo/index.html`

| Criterion | Evidence |
|---|---|
| 1 Claim types from the regulators | `test_every_type_has_an_official_source_and_a_fix` |
| 2 Flags by type | `test_claims_are_flagged`, `test_one_sentence_can_break_several_rules` |
| 3 Shows a precedent | `test_flags_come_with_a_real_letter`, `test_shipped_quotes_are_few_and_name_nobody` |
| 4 Honest version passes | `test_plain_statements_pass`, `test_a_denial_does_not_cover_the_next_claim` |
| 5 Real page text | `test_page_text`, `test_splitting_*`, `test_long_or_odd_text_is_quick` |
| 6 Later letters | `study/test.json`: 73 of 86 claims flagged, against 39 for five phrases |

## Known gaps

- False flags on real clinic pages were not measured.
- 7 of 27 pharmacy-status claims in later letters were missed.
- Logos on vials and photos are not read.
