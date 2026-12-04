"""Card -> AIT procedure: V1 Worked example 7.1 numbers, catalogue checks, argument encoding,
canonical form checked by this tool and by the simulator's own validator (external process)."""
import re

import pytest

from aitk_common import PROCS, run_sim
from c2o_ait_kit import canonical, card, catalog
from c2o_ait_kit.procedure import build, parse_tc, skeleton_from_phase_a

COM001 = "commissioning/eps_checkout.md"


@pytest.fixture(scope="module")
def com001(cat):
    return build(card.load(PROCS / COM001), cat, id="AIT-EPS-001", classification="GGSSSSG")


def test_v1_worked_example_7_1(com001):
    c = com001.counts
    assert (c["commands"], c["card_gonogo"]) == (10, 7)                       # V1 C7.1
    assert c["verify_lines"] == 14                                             # C7.2
    assert (c["verify_convertible"], c["verify_operator"]) == (7, 7)           # C7.3
    assert c["tlm_checks"] == 11                                               # C7.4
    assert c["verify_by_class"] == {"G": 6, "S": 8, "O": 0}                    # C7.5
    assert c["errors"] == 0


def test_book_regexes_as_second_route(repo):
    """Independent route: the constrained-form rules of V1 ch07_egse.py, re-typed here from the
    chapter text (range -> 2 checks, comparison -> 1), applied line by line to COM-001."""
    text = (PROCS / COM001).read_text(encoding="utf-8")
    body = text.split("## Procedure Steps")[1].split("## Off-Nominal")[0]
    head = re.compile(r"^\*\*Verify:\*\*\s*`[a-z_]+\.[a-z0-9_]+`\s*\(0x[0-9A-Fa-f]+\)\s*(.*)")
    rng = re.compile(r"in range \[[-\d.]+\s*\w*,\s*[-\d.]+\s*\w*\]\s*within \d+s")
    cmp_ = re.compile(r"([<>]=?|=)\s*~?[-\d.]+\s*(%|W|V)?\s*within \d+s")
    lines = [ln for ln in body.splitlines() if ln.startswith("**Verify:**")]
    conv = checks = 0
    for ln in lines:
        m = head.match(ln)
        if m and rng.search(m.group(1)):
            conv, checks = conv + 1, checks + 2
        elif m and cmp_.search(m.group(1)):
            conv, checks = conv + 1, checks + 1
    assert (len(lines), conv, checks) == (14, 7, 11)


def test_finds_v1_dr_08_and_the_approximate_criterion(com001):
    codes = {(f.code, f.ref) for f in com001.findings}
    assert ("GET_PARAM_COMMENT", "6.2") in codes                 # 0x0108 is eps.eclipse_flag, not load power
    assert ("APPROXIMATE", "4.3") in codes                       # "= ~0W" (V1 7.4 item 1)
    assert all(f.severity == "warning" for f in com001.findings)


def test_order_inside_a_step_is_kept(com001):
    """V1 7.4 item 2: the 'under load' check must sit between EPS_POWER_ON and EPS_POWER_OFF."""
    s7 = [s for s in com001.steps if s["card_step"] == "7" and s["type"] in ("command", "tlm_check")]
    kinds = [(s["type"], s.get("mnemonic") or s.get("parameter")) for s in s7]
    assert kinds == [("command", "EPS_POWER_ON"), ("tlm_check", "eps.bus_voltage"),
                     ("tlm_check", "eps.bus_voltage"), ("command", "EPS_POWER_OFF")]


def test_arguments_encoded_from_the_catalogue(com001):
    by = {s["ref"]: s for s in com001.steps}
    assert by["1.1"]["sid"] == 1 and by["1.1"]["service"] == 3
    assert by["2.1"]["param_id"] == 0x0100
    assert by["7.3"]["func_id"] == 19 and by["7.3"]["params"] == [5]


def test_catalogue_errors_detected(cat):
    text = ("# TST-001: bad card\n\n## Procedure Steps\n\n### Step 1 — x\n"
            "**TC:** `EPS_POWER_ON(line_index=5)` (Service 8, Subtype 1, func_id 99)\n"
            "**TC:** `NO_SUCH_COMMAND` (Service 8, Subtype 1)\n"
            "**TC:** prose with no mnemonic\n"
            "**Verify:** `eps.bus_voltage` (0x0106) > 28 V within 5s\n"
            "**Verify:** `eps.no_such` (0x0999) > 1 within 5s\n"
            "**Verify:** `eps.bus_voltage` (0x0105) > 28 W within 5s\n")
    p = build(card.parse(text), cat)
    codes = sorted(f.code for f in p.findings)
    assert codes == ["TC_MISMATCH", "TC_NO_MNEMONIC", "TC_UNKNOWN", "TM_ID_MISMATCH", "TM_UNIT", "TM_UNKNOWN"]
    assert len(p.errors) == 5


def test_classification_and_subset_errors(cat):
    c = card.load(PROCS / COM001)
    with pytest.raises(ValueError, match="letters"):
        build(c, cat, classification="GGS")
    with pytest.raises(ValueError, match="G, S or O"):
        build(c, cat, classification="GGSSSSX")
    with pytest.raises(ValueError, match="unknown steps"):
        build(c, cat, include_steps=["9"])
    p = build(c, cat, include_steps=[1, 2, 7], classification={str(i): "G" for i in range(1, 8)})
    assert {s["card_step"] for s in p.steps} == {"1", "2", "7"} and p.counts["steps_by_class"]["G"] == 3


def test_parse_tc():
    t = parse_tc("`GET_PARAM(param_id=0x0108)` (Service 20, Subtype 1) — total load power")
    assert (t["mnemonic"], t["args"], t["service"], t["subtype"], t["comment"]) == \
        ("GET_PARAM", {"param_id": 0x108}, 20, 1, "total load power")
    t = parse_tc("`EPS_POWER_OFF(line_index=5)` (Service 8, Subtype 1, func_id 20) — restore")
    assert t["func_id"] == 20 and t["args"] == {"line_index": 5}


def test_all_cards_convert_to_valid_canonical_steps(cat):
    """Every shipped card converts; this tool's checker and the simulator's validator
    (run as a separate program) both accept every step list."""
    procs = {}
    for f in sorted(PROCS.rglob("*.md")):
        text = f.read_text(encoding="utf-8")
        if "## Procedure Steps" not in text:
            continue
        p = build(card.parse(text, str(f)), cat)
        assert not canonical.validate(p.steps), f
        assert not any(x.code == "SCHEMA" for x in p.findings), f
        procs[p.card.id] = p.steps
    assert len(procs) >= 60
    out = run_sim({"validate": procs})
    bad = {k: v for k, v in out["validate"].items() if v}
    assert not bad, bad


def test_sim_adapter_agrees_on_com001(repo):
    """Second route for C7.1: the MCS's own Markdown adapter (external process) also finds
    10 commands and 7 GO/NO-GO, and converts none of the Verify lines."""
    out = run_sim({"markdown": {"COM-001": str(PROCS / COM001)}})["markdown"]["COM-001"]
    assert (out["command"], out["go_nogo"], out["tlm_check"]) == (10, 7, 0)


def test_canonical_checker_rejects_bad_steps():
    bad = [{"type": "command", "service": "3"}, {"type": "wait", "seconds": -1},
           {"type": "tlm_check", "parameter": "", "condition": "~"},
           {"type": "branch", "parameter": "a.b", "on_true": "nowhere"}, {"type": "jump"},
           {"type": "go_nogo"}, {"type": "label"}, {"type": "command", "service": 8, "subtype": 1, "params": [300]}]
    probs = canonical.validate(bad)
    assert len(probs) >= 9
    assert canonical.compare(28.6, ">=", 28.4) and not canonical.compare(28.3, "ge", 28.4)
    assert canonical.compare("NADIR", "==", "NADIR")


def test_phase_a_limiting_case(repo):
    """TOOL_MAP section 0: SpaceCDF's Phase A test list (services/ait.py DEFAULT_TESTS, read as
    data with ast) gives a procedure header whose identification, model, facility and
    requirement links equal SpaceCDF's, with no steps."""
    import ast
    src = (repo / "design/packages/spacecdf-server/src/spacecdf_server/services/ait.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    tests = None
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if isinstance(target, ast.Name) and target.id == "DEFAULT_TESTS":
            tests = ast.literal_eval(node.value)
    assert tests
    from c2o_ait_kit.cases import PROC_KEYS
    for t in tests:
        sk = skeleton_from_phase_a(t)
        assert set(sk) - {"steps", "title"} <= PROC_KEYS
        assert (sk["id"], sk["title"], sk["facility"]) == (t["code"], t["name"], t["facility"])
        assert sk["steps"] == [] and [r["id"] for r in sk["requirements"]] == list(t["match"].get("codes", []))
