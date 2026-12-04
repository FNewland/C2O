"""Requirement files and graph checks; closed-form counts on hand-made graphs."""
import pytest

from c2o_se_trace import graph, model
from c2o_se_trace.model import SchemaError


def _write(tmp_path, body, name="r.yaml"):
    p = tmp_path / name
    p.write_text("schema: c2o.se_trace.requirements/1\nspec: T\nrequirements:\n" + body, encoding="utf-8")
    return p


def _req(i, level, parent=(), method=("A",), closes_at=None, tbx=None):
    d = {"id": i, "text": f"{i} shall be 1 m.", "level": level, "parent": list(parent), "method": list(method)}
    if closes_at:
        d["closes_at"] = closes_at
    if tbx:
        d["tbx"] = tbx
    return model.parse_requirement(d, "test")


def test_unknown_and_missing_keys_refused(tmp_path):
    with pytest.raises(SchemaError, match="unknown keys"):
        model.load_requirements(_write(tmp_path, "  - {id: A, text: x, level: system, colour: blue}\n"))
    with pytest.raises(SchemaError, match="'text' is required"):
        model.load_requirements(_write(tmp_path, "  - {id: A, level: system}\n"))
    with pytest.raises(SchemaError, match="method"):
        model.load_requirements(_write(tmp_path, "  - {id: A, text: x, level: system, method: [X]}\n"))
    with pytest.raises(SchemaError, match="level"):
        model.load_requirements(_write(tmp_path, "  - {id: A, text: x, level: galaxy}\n"))
    with pytest.raises(SchemaError, match="comparator"):
        model.load_requirements(_write(tmp_path, "  - {id: A, text: x, level: system, config: [{key: a.yaml:b, threshold: 1}]}\n"))
    p = tmp_path / "bad.yaml"
    p.write_text("schema: c2o.se_trace.requirements/2\nrequirements: []\n", encoding="utf-8")
    with pytest.raises(SchemaError, match="schema"):
        model.load_requirements(p)


def test_level_codes_and_appendix_b_key_form(tmp_path):
    p = _write(tmp_path, "  - {id: A, text: x, level: SSR, method: 'T+A', closes_at: IOV,\n"
                         "     config: [{key: 'subsystems/prop.yaml#propellant_mass_kg', compare: '>=', threshold: '0.4 kg'}]}\n")
    r = model.load_requirements(p)[0]
    assert r.level == "subsystem" and r.method == ["T", "A"] and r.closes_at == "CRR"
    assert r.config[0].key == "subsystems/prop.yaml:propellant_mass_kg"


def test_closed_form_coverage_on_a_small_graph():
    # M1 -> S1 -> SS1 ; M1 -> S2 (no child) ; SS2 orphan ; I1 under S1 without method
    reqs = [_req("M1", "mission"), _req("S1", "system", ["M1"]), _req("S2", "system", ["M1"]),
            _req("SS1", "subsystem", ["S1"], closes_at="CDR"), _req("SS2", "subsystem"),
            _req("I1", "interface", ["S1"], method=())]
    s = graph.structure(reqs)
    assert s.orphans == ["SS2"] and s.upward_pct == pytest.approx(100 * 4 / 5)       # 4 of 5 below mission
    assert s.widows == ["S2"] and s.downward_pct == pytest.approx(100 * 2 / 3)       # M1, S1 have children
    assert s.no_method == ["I1"] and s.method_pct == pytest.approx(100 * 5 / 6)
    assert s.verification_pct == pytest.approx(100 / 6)
    assert graph.impact("M1", s.children) == ["I1", "S1", "S2", "SS1"]
    assert not s.errors


def test_structural_errors_are_found():
    reqs = [_req("A", "system", ["B"]), _req("B", "system", ["A"]), _req("A", "system"),
            _req("C", "subsystem", ["Z"])]
    s = graph.structure(reqs)
    assert s.duplicates == ["A"]
    assert ("C", "Z") in s.missing_parents
    assert any(set(c) == {"A", "B"} for c in s.cycles)
    assert len(s.errors) == 3


def test_tbx_burn_down_counts():
    reqs = [_req("A", "system", tbx=[{"kind": "TBD", "closed_at": "PDR"}]),
            _req("B", "system", tbx=[{"kind": "TBC", "closed_at": "CDR"}]),
            _req("C", "system", tbx=[{"kind": "TBD"}])]
    reg = graph.tbx_register(reqs, ("SRR", "PDR", "CDR"))
    assert reg["open_at"] == {"SRR": 3, "PDR": 2, "CDR": 1}
    assert reg["by_kind"] == {"TBD": 2, "TBC": 1}


def test_seed_set_metrics_match_chapter_2(seed):
    """D2 Chapter 2 (analysis/NUMBERS_ch02.md 2.1-2.4): 47 requirements, 97.6 / 90.5 / 97.9 %."""
    s = graph.structure(seed)
    assert s.n == 47 and s.by_level == {"mission": 6, "system": 15, "subsystem": 16, "interface": 6, "operations": 4}
    assert round(s.upward_pct, 1) == 97.6 and s.orphans == ["SSR-TCS-002"]
    assert round(s.downward_pct, 1) == 90.5 and s.widows == ["SR-PWR-002", "SR-EOL-001"]
    assert round(s.method_pct, 1) == 97.9 and s.no_method == ["IR-AOCS-001"]
    assert graph.tbx_register(seed)["open_at"] == {"SRR": 9, "PDR": 5, "CDR": 2}
    assert graph.impact("MR-002", s.children) == ["SR-DV-001", "SSR-PROP-001", "SSR-PROP-002"]
    assert len(graph.impact("SR-PWR-001", s.children)) == 8
    # second route: hand counts from the level table
    below = 47 - 6
    assert s.upward_pct == pytest.approx(100 * (below - 1) / below)
    assert s.downward_pct == pytest.approx(100 * (21 - 2) / 21)


def test_appendix_b_threshold_with_separate_unit():
    t = model.parse_trace({"derive": "1", "compare": ">=", "threshold": 64.1, "unit": "m/s"}, "test")
    assert t.threshold == "64.1 m/s"
