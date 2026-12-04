"""Quality rules: one failing example per rule (D2 Appendix B case B-7); the seed-set findings;
SpaceCDF's engine when the checkout has it."""
import pytest

from c2o_se_trace import model, quality

GOOD = "The battery shall have a capacity of no less than 100 Wh."
EXAMPLES = {     # rule id -> a requirement that breaks only that rule
    "FORBIDDEN": "The radiator shall have a large area of no less than 0.2 m2.",
    "NO-SHALL": "The battery capacity is no less than 100 Wh.",
    "MULTI-SHALL": "The computer shall boot in 10 s and shall log the boot event.",
    "COMPOUND": "The imager shall reach an SNR of 200 and a radiometric accuracy of 5 %.",
    "NO-NUMBER": "The on-board computer shall be cold-redundant.",
}


def _r(text, level="system"):
    return model.parse_requirement({"id": "X-1", "text": text, "level": level}, "test")


def test_good_requirement_passes_every_rule():
    assert quality.check_requirement(_r(GOOD), quality.load_rules("d2")) == []


@pytest.mark.parametrize("rule,text", sorted(EXAMPLES.items()))
def test_each_example_fails_exactly_its_rule(rule, text):
    found = quality.check_requirement(_r(text), quality.load_rules("d2"))
    assert [f.rule for f in found] == [rule]


def test_every_rule_has_an_example():
    assert {r["id"] for r in quality.load_rules("d2").rules} == set(EXAMPLES)


def test_mission_level_skips_the_number_rule():
    assert quality.check_requirement(_r(EXAMPLES["NO-NUMBER"], "mission"), quality.load_rules("d2")) == []


def test_seed_set_findings_match_chapter_2(seed):
    got = quality.by_requirement(quality.check_all(seed, "d2"))
    assert got == {
        "MR-002": ["possible compound requirement"], "SR-PL-003": ["possible compound requirement"],
        "SR-RED-001": ["no quantified threshold"], "SR-THM-001": ["no quantified threshold"],
        "SR-STR-001": ["forbidden term: adequate", "no quantified threshold"],
        "SSR-PL-002": ["possible compound requirement"],
        "SSR-STR-001": ["forbidden term: sufficient", "no quantified threshold"],
        "OR-003": ["no quantified threshold"], "OR-004": ["no quantified threshold"]}


def test_spacecdf_engine_when_available(repo):
    eng = quality.spacecdf_engine(repo)
    if eng is None:
        pytest.skip("SpaceCDF requirement_quality not importable")
    f = quality.check_spacecdf([_r("The structure shall be sized with sufficient stiffness.")], eng)
    assert any(x.rule == "R7-VAGUE" for x in f)
    assert quality.check_spacecdf([_r(GOOD)], eng) == [] or all(x.severity != "error"
                                                                 for x in quality.check_spacecdf([_r(GOOD)], eng))
