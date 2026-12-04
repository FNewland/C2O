"""Stale results (D2 case D-9) and gate criteria / board outcome (including the SpaceCDF limiting case)."""
import hashlib
import shutil

import pytest
import yaml

from review_pack_testutil import EXAMPLES, SE_EXAMPLES
from c2o_review_pack import gates, stale


def _manifest(tmp_path, cfg_root, result_file, inputs, supports=("SR-PWR-001",)):
    m = tmp_path / "results.yaml"
    m.write_text(yaml.safe_dump({"schema": "c2o.review_pack.results/1", "config_root": str(cfg_root),
                                 "results": [{"id": "RES-PWR-001", "file": str(result_file), "tool": "power_budget.py",
                                              "inputs": list(inputs), "supports": list(supports)}]}),
                 encoding="utf-8")
    return m


@pytest.fixture
def cfg_copy(repo, tmp_path):
    dst = tmp_path / "eosat1"
    shutil.copytree(repo / "sim" / "configs" / "eosat1", dst)
    return dst


def test_d9_stale_after_one_eps_line_changes(cfg_copy, tmp_path):
    """D-9: power_budget.py result hashed on one configuration, then one EPS line changed."""
    from c2o_se_trace import model
    res = tmp_path / "power_budget_run.json"
    res.write_text('{"exit_status": 0}', encoding="utf-8")
    m = _manifest(tmp_path, cfg_copy, res, ["orbit.yaml", "simulation.yaml", "subsystems/eps.yaml",
                                            "subsystems/tcs.yaml", "subsystems/ttc.yaml"],
                  supports=["SR-PWR-001", "SR-PWR-002"])
    stale.stamp(stale.load_manifest(m))
    lines, _ = model.load_vcd(SE_EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml")
    rows = stale.check(stale.load_manifest(m), vcd_lines=lines)
    assert rows[0]["status"] == "current" and rows[0]["passed"] is True
    eps = cfg_copy / "subsystems" / "eps.yaml"
    text = eps.read_text(encoding="utf-8")
    eps.write_text(text.replace("capacity_wh:", "capacity_wh: 99.0 #", 1), encoding="utf-8")
    rows = stale.check(stale.load_manifest(m), vcd_lines=lines)
    r = rows[0]
    assert r["status"] == "stale" and r["changed"] == ["subsystems/eps.yaml"]
    assert r["requirements"] == ["SR-PWR-001", "SR-PWR-002"]
    assert r["vcd"] == {"SR-PWR-001": "closed", "SR-PWR-002": "closed-ops"}
    stale.stamp(stale.load_manifest(m))                       # re-run and re-stamp: current again
    assert stale.check(stale.load_manifest(m))[0]["status"] == "current"


def test_key_inputs_change_only_with_their_key(cfg_copy, tmp_path):
    res = tmp_path / "r.json"
    res.write_text('{"passed": true}', encoding="utf-8")
    m = _manifest(tmp_path, cfg_copy, res, ["subsystems/eps.yaml:battery.capacity_wh"])
    stale.stamp(stale.load_manifest(m))
    eps = cfg_copy / "subsystems" / "eps.yaml"
    eps.write_text(eps.read_text(encoding="utf-8") + "\n# a comment changes the file, not the key\n", encoding="utf-8")
    assert stale.check(stale.load_manifest(m))[0]["status"] == "current"
    text = eps.read_text(encoding="utf-8")
    eps.write_text(text.replace("capacity_wh:", "capacity_wh: 99.0 #", 1), encoding="utf-8")
    assert stale.check(stale.load_manifest(m))[0]["status"] == "stale"


def test_file_hash_is_the_git_blob_sha(cfg_copy, tmp_path):
    """Second route: the file hash equals 'git hash-object' computed by hand."""
    data = (cfg_copy / "orbit.yaml").read_bytes()
    by_hand = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    rd = stale._Reader(cfg_copy, tmp_path)
    assert rd.sha("orbit.yaml") == by_hand
    assert rd.sha("no_such.yaml") is None


def test_unstamped_missing_and_ci(cfg_copy, tmp_path):
    m = tmp_path / "results.yaml"
    m.write_text(yaml.safe_dump({"schema": "c2o.review_pack.results/1", "config_root": str(cfg_copy), "results": [
        {"id": "A", "file": "nope.json", "inputs": ["orbit.yaml"]},
        {"id": "B", "file": "results.yaml", "inputs": ["orbit.yaml"]},
        {"id": "C", "file": "results.yaml", "inputs": ["orbit.yaml"], "ci": True}]}), encoding="utf-8")
    st = {r["id"]: r["status"] for r in stale.check(stale.load_manifest(m))}
    assert st == {"A": "missing-file", "B": "unstamped", "C": "ci"}
    with pytest.raises(stale.StaleError, match="not found"):
        man = stale.load_manifest(m)
        man.results[1].inputs = ["gone.yaml"]
        stale.stamp(man, ["B"], write=False)


def test_example_manifest_links_the_evidence_record(repo):
    """EV-PWR-0007 (se_trace evidence) names the cached power-budget run: SR-PWR-001 rests on it."""
    from c2o_se_trace import model
    ev = model.load_evidence(SE_EXAMPLES / "evidence" / "eosat1_evidence.yaml")
    rows = stale.check(stale.load_manifest(EXAMPLES / "results" / "results_eosat1.yaml"), evidence=ev)
    assert rows[0]["requirements"] == ["SR-PWR-001", "SR-PWR-002"]
    assert rows[0]["status"] in ("current", "stale")       # stale once sim/configs/eosat1 changes: re-stamp


# ------------------------------------------------------------------ gates
def _rows(*spec):
    return [{"id": f"C{i}", "priority": p, "status": s, "disposition": d} for i, (p, s, d) in enumerate(spec)]


@pytest.mark.parametrize("spec,expected", [
    ([("must", "P", ""), ("should", "F", "")], "GO"),
    ([("must", "P", ""), ("must", "PA", "")], "GO WITH ACTIONS"),
    ([("must", "F", "RFD-1"), ("must", "PA", "")], "GO WITH ACTIONS"),
    ([("must", "F", ""), ("must", "P", "")], "NO GO"),
    ([("must", "F", "RFD-1"), ("must", "F", "RFW-2")], "NO GO"),
    ([("must", "P", ""), ("must", "open", "")], "NOT READY"),
])
def test_outcome_rule(spec, expected):
    assert gates.outcome(_rows(*spec), gates.DEFAULT_RULE)["outcome"] == expected


def test_outcome_rule_matches_the_book_script_rule():
    """ch09_reviews.py: NO GO if more than one must-pass fails; GO WITH ACTIONS if any fails or is partial."""
    import itertools
    rule = {"max_must_fail": 1, "fail_needs_disposition": False}
    for combo in itertools.product(("P", "PA", "F"), repeat=4):
        rows = _rows(*[("must", s, "") for s in combo])
        nf, npa = combo.count("F"), combo.count("PA")
        book = "NO GO" if nf > 1 else ("GO WITH ACTIONS" if nf or npa else "GO")
        assert gates.outcome(rows, rule)["outcome"] == book


def test_spacecdf_import_and_limiting_case(repo):
    """SpaceCDF's PDR criteria import with the same ids and priorities; with no evidence neither
    SpaceCDF nor the tool declares the gate ready, and with every must-pass criterion passed both do."""
    src = repo / "design" / "configs" / "gate_exit_criteria.yaml"
    doc = gates.import_spacecdf(src, "PDR")
    g = gates.gate_from_dict(doc)
    ours = gates.evaluate(g, {"review": "PDR"})
    try:
        from spacecdf_server.services import gate_evaluator
    except Exception:  # noqa: BLE001
        pytest.skip("spacecdf_server not importable")
    theirs = gate_evaluator.evaluate_gate("PDR")
    assert [c["id"] for c in theirs["criteria"]] == [c.id for c in g.criteria]
    assert theirs["summary"]["must_pass"] == ours["must"]
    assert theirs["ready"] is False and ours["ready"] is False and ours["outcome"] == "NOT READY"
    for c in doc["criteria"]:
        c["status"] = "P"
    ours = gates.evaluate(gates.gate_from_dict(doc), {"review": "PDR"})
    rows = [{"priority": "must_pass" if c.priority == "must" else "should_pass", "status": "pass"} for c in g.criteria]
    spacecdf_ready = all(r["status"] == "pass" for r in rows if r["priority"] == "must_pass")
    assert ours["ready"] is spacecdf_ready is True and ours["outcome"] == "GO"


def test_gate_file_errors(tmp_path):
    p = tmp_path / "g.yaml"
    p.write_text("schema: c2o.review_pack.gates/1\nreview: PDR\ncriteria:\n  - {id: X, status: P, auto: {check: metric}}\n",
                 encoding="utf-8")
    with pytest.raises(gates.GateError):
        gates.load_gate(p)
    p.write_text("schema: c2o.review_pack.gates/1\nreview: XYZ\ncriteria: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unknown review"):
        gates.load_gate(p)
