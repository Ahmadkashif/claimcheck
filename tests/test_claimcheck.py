import json
import re
import socket
from pathlib import Path

import pytest

from claimcheck.cli import main
from claimcheck.core import precedents, review
from claimcheck.read import page_text, sentences
from claimcheck.rules import KINDS, RULES, check

ROOT = Path(__file__).resolve().parent.parent


def kinds(s):
    return {h.kind for h in check(s)}


# 1. Claim types

def test_every_type_has_an_official_source_and_a_fix():
    assert {k for k, _, _ in RULES} == set(KINDS)
    assert all(re.match(r"https://www\.(fda\.gov|law\.cornell\.edu/cfr)/", k.source) and k.fix and k.why for k in KINDS.values())
    assert not any(check(s) for k in KINDS.values() for s in sentences(k.fix)), "a safer wording must pass its own check"


# 2. Flags

@pytest.mark.parametrize("text,kind", [
    ("Our shot has the same active ingredient as Ozempic.", "same"),
    ("Think of it as generic Wegovy.", "same"),
    ("Tirzepatide (Mounjaro)", "same"),
    ("A budget-friendly alternative to Zepbound", "same"),
    ("SAME ACTIVE INGREDIENT AS WEGOVY® & OZEMPIC®", "same"),
    ("FDA-approved weight loss medicine", "approved"),
    ("Every batch is tested for potency and purity.", "approved"),
    ("Clinically proven to cut cravings", "proven"),
    ("Mixed at an FDA-registered facility", "facility"),
    ("Our licensed pharmacies guarantee the highest quality.", "facility"),
    ("Try our compounded semaglutide today", "maker"),
    ("Made in the USA", "origin"),
    ("Members lose 18% of their body weight", "results"),
    ("Lose 30 pounds in 30 days!", "results"),
    ("No side effects", "results"),
])
def test_claims_are_flagged(text, kind):
    assert kind in kinds(text)


def test_one_sentence_can_break_several_rules():
    assert {"same", "proven", "approved"} <= kinds("Clinically proven, FDA-approved and with the same active ingredient as Ozempic")


# 3. Precedents

def test_flags_come_with_a_real_letter():
    (flag,) = review("Our shot has the same active ingredient as Ozempic.")[1]
    p = flag.precedent
    assert p.url.startswith("https://www.fda.gov/") and "/warning-letters/" in p.url and p.date >= "20230101" and p.letters > 20


def test_shipped_quotes_are_few_and_name_nobody():
    q = precedents()["quotes"]
    assert 10 <= len(q) <= 40
    for x in q:
        assert not re.search(r"ozempic|wegovy|mounjaro|zepbound|rybelsus|saxenda|®|™|https?:|\bdr\b\.?", x["text"], re.I)
        assert x["url"].startswith("https://www.fda.gov/") and x["rule"] in {h.rule for s in sentences(x["text"]) for h in check(s)}


# 4. The honest version passes

@pytest.mark.parametrize("text", [
    "Compounded semaglutide is not FDA-approved.",
    "Compounded drugs are not approved by the FDA.",
    "It isn’t the same as Wegovy.",
    "This is not a generic version of Ozempic.",
    "Compounded medicines have not been evaluated by the FDA for safety.",
    "Is compounded semaglutide FDA-approved?",
    "Wegovy is FDA-approved.",
    "Common side effects include nausea.",
    "You will talk to a clinician first.",
    "An early goal might be to lose 5% of your weight.",
])
def test_plain_statements_pass(text):
    assert not check(text)


def test_a_denial_does_not_cover_the_next_claim():
    assert "same" in kinds("It is not FDA-approved, but it has the same active ingredient as Ozempic.")
    assert "approved" in kinds("Not only FDA-approved, but cheap")


# 5. Real page text

def test_page_text():
    html = """<html><head><title>FDA-approved</title><style>p{}</style></head><body><nav><a>Home</a></nav>
    <p>Same <b>active</b>\n ingredient&nbsp;as Ozempic<sup>&reg;</sup></p><script>var a="generic Wegovy"</script>
    <div hidden>Clinically proven</div><div style="display: none"><p>Clinically proven</p></div><img src=x alt="Generic Zepbound"><ul><li>One<li>Two</ul></body></html>"""
    s = sentences(page_text(html))
    assert s == ["Home", "Same active ingredient as Ozempic®", "Generic Zepbound", "One", "Two"]
    assert len(review(html)[1]) == 2


def test_splitting_keeps_short_forms_together():
    assert sentences("Take 0.25 mg a week. It is made in the U.S. by hand.\n• Next line") == ["Take 0.25 mg a week.", "It is made in the U.S. by hand.", "Next line"]


def test_long_or_odd_text_is_quick():
    import time
    t = time.time()
    review("same generic fda approved compounded " * 4000)
    review("a" * 200_000)
    assert time.time() - t < 5


def test_command_line(tmp_path, capsys):
    f = tmp_path / "ad.txt"
    f.write_text("Clinically proven weight loss.\nWe are open late.", encoding="utf-8")
    assert main(["check", str(f)]) == 0
    out = capsys.readouterr().out
    assert "1 of 2 sentences flagged" in out and "not legal advice" in out
    assert main(["check", str(f), "--json", "--fail"]) == 1
    assert json.loads(capsys.readouterr().out)["flags"][0]["type"] == "proven"
    for bad in (b"", b"\x89PNG\0\0\0"):
        f.write_bytes(bad)
        assert main(["check", str(f)]) == 2 and capsys.readouterr().err.startswith("claimcheck: ")
    assert main(["check", str(tmp_path / "none")]) == 2


def test_demo_offline(monkeypatch, tmp_path, capsys):
    def no(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(socket, "socket", no)
    assert main(["demo", "--out", str(tmp_path / "i.html")]) == 0
    page = (tmp_path / "i.html").read_text()
    assert "made-up clinic" in page and "not legal advice" in page and not re.search(r'<(script|link|img)[^>]+(src|href)=', page)


# 6. The published check

def test_results():
    d = json.loads((ROOT / "src/claimcheck/results.json").read_text())
    assert d == json.loads((ROOT / "study/test.json").read_text()) and d["split"] == "test" and len(d["methods"]) == 3
