"""``context`` and ``seeded_from`` are provenance (TOOLS_WEB section 11), not tool inputs:
load_case and read_case drop them before the unknown-key check."""
import pytest

from c2o_core import casefile


def _write(tmp_path, extra):
    p = tmp_path / "case.yaml"
    p.write_text("schema: c2o.demo.case/1\naltitude: 513 km\n" + extra, encoding="utf-8")
    return p


def test_meta_keys_are_dropped(tmp_path):
    p = _write(tmp_path, "context: {phase: B}\nseeded_from:\n  - {tool: orbenv, output: rho, value: 1.0, into: rho}\n")
    doc = casefile.load_case(p, "c2o.demo.case/1", {"altitude"}, dims={"altitude": "length"})
    assert doc["altitude"] == pytest.approx(513e3)
    assert "context" not in doc and "seeded_from" not in doc
    case = casefile.read_case(p, "c2o.demo.case/1", {"altitude"})
    assert "context" not in case.raw


def test_other_unknown_keys_still_refused(tmp_path):
    p = _write(tmp_path, "contexts: {phase: B}\n")
    with pytest.raises(casefile.CaseError, match="unknown keys"):
        casefile.load_case(p, "c2o.demo.case/1", {"altitude"})


def test_without_meta():
    assert casefile.without_meta({"a": 1, "context": {}, "seeded_from": []}) == {"a": 1}
    assert casefile.without_meta([1]) == [1]
