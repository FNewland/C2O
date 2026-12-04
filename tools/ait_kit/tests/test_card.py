"""Card parser: field and section reading, and an independent line scan of all 73 cards."""
import pytest

from aitk_common import PROCS, line_scan
from c2o_ait_kit import card


def test_com001_fields(repo):
    c = card.load(PROCS / "commissioning" / "eps_checkout.md")
    assert (c.id, c.title) == ("COM-001", "EPS Power System Checkout")
    assert c.fields["Subsystem"] == "EPS" and c.fields["Revision"].startswith("2.0")
    assert c.fields["Entry state"].startswith("LEOP-003 exit state")
    assert len(c.prerequisites) == 6 and len(c.postconditions) == 8
    assert [s.id for s in c.steps] == [str(i) for i in range(1, 8)]
    assert c.step("7").title.startswith("Bus Voltage Regulation")
    kinds = [i.kind for i in c.step("7").items]
    assert kinds == ["action", "action", "tc", "verify", "tc", "verify", "verify", "gonogo"]


def test_every_card_matches_an_independent_line_scan(repo):
    """Second route: steps, TC, Verify and GO/NO-GO counts of every shipped card."""
    files = sorted(PROCS.rglob("*.md"))
    assert len(files) >= 73
    n = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        if "## Procedure Steps" not in text:
            continue
        c = card.parse(text, str(f))
        got = {"steps": len(c.steps), "tc": c.count("tc"), "verify": c.count("verify"),
               "gonogo": c.count("gonogo")}
        assert got == line_scan(text), f
        n += 1
    assert n >= 60


def test_card_lettered_steps_and_continuations():
    text = ("# LEOP-099: Test card\n**Subsystem:** X\n\n## Procedure Steps\n\n### Step 5a --- Lettered\n"
            "**Verify:** `eps.bat_soc` (0x0101) > 70% within\n10s wrapped\n**GO/NO-GO:** ok\n\n"
            "## Post-Conditions\n- [ ] done\n  continued\n")
    c = card.parse(text)
    assert c.steps[0].id == "5a" and c.steps[0].title == "Lettered"
    assert c.steps[0].items[0].text.endswith("within 10s wrapped")
    assert c.postconditions == ["done continued"]


def test_missing_heading_refused():
    with pytest.raises(ValueError, match="heading"):
        card.parse("no heading here\n")
