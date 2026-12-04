"""Hand-over package: EIDP index, se_trace evidence (read back by se_trace), ait_kit status,
CycloneDX export (validated by the Apache-2.0 cyclonedx-python-lib when installed)."""
import json

import pytest
import yaml

from c2o_mfg.cases import run_handover
from c2o_mfg.handover import build, cyclonedx, eidp_items
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml

HO = "eosat1_handover_pfm.yaml"


def test_eidp_index_has_the_18_annex_b_items():
    items = eidp_items()["items"]
    assert [i["n"] for i in items] == list(range(1, 19))
    h = build(EXAMPLES / HO)
    st = {e["key"]: e["status"] for e in h.eidp}
    assert st["abcl"] == st["ncr_list"] == st["mip_reports"] == st["rfd_rfw_status"] == "generated"
    assert st["delivery_review_minutes"] == "missing"            # the review has not happened yet
    assert sum(1 for e in h.eidp if e["status"] == "missing") == 4


def test_evidence_records_and_results():
    h = build(EXAMPLES / HO)
    ev = {e["requirement"]: e for e in h.evidence}
    assert ev["SR-MASS-001"]["result"] == "fail"                  # 12.03 kg dry > 11.60 kg (D2: SR-MASS-001 fails)
    assert ev["SR-RED-001"]["result"] == "pass" and ev["PA-05"]["result"] == "pass"
    assert all(e["kind"] == "inspection" and e["configuration_tag"] == "eosat1-AR" for e in h.evidence)


def test_evidence_file_loads_in_se_trace(tmp_path, repo, monkeypatch):
    monkeypatch.syspath_prepend(str(repo / "tools" / "se_trace" / "src"))
    try:
        from c2o_se_trace.model import load_evidence
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"se_trace not importable: {e}")
    res = run_handover(EXAMPLES / HO)
    p = tmp_path / "ev.yaml"
    p.write_text(res.files["se_trace_evidence.yaml"], encoding="utf-8")
    ev = load_evidence(p)
    assert [e.requirement for e in ev] == ["SR-MASS-001", "SR-RED-001", "PA-05"]
    assert [e.result for e in ev] == ["fail", "pass", "pass"]


def test_integration_status_blocks_open_items(tmp_path):
    d = copy_examples(tmp_path)

    def reopen(doc):
        doc["steps"][-1]["record"] = {}
    edit_yaml(d / "eosat1_traveller_harness.yaml", reopen)
    edit_yaml(d / "eosat1_asbuilt_pfm.yaml", lambda doc: doc["ncrs"][0].update({"status": "open"}))
    res = run_handover(d / HO)
    assert not res.passed
    bad = {i["ci"]: i["reasons"] for i in res.data["integration"]["items"] if not i["ready"]}
    assert set(bad) == {"1190-PFM", "1310-PFM"}
    assert "incomplete" in bad["1190-PFM"][0] and "NCR NCR-PFM-004 open" in bad["1310-PFM"]


def test_cyclonedx_structure_and_determinism():
    h = build(EXAMPLES / HO)
    a, b = cyclonedx(h.asbuilt), cyclonedx(build(EXAMPLES / HO).asbuilt)
    assert a == b and a["specVersion"] == "1.6" and a["serialNumber"].startswith("urn:uuid:")
    refs = {c["bom-ref"] for c in a["components"]} | {a["metadata"]["component"]["bom-ref"]}
    assert len(refs) == len(h.asbuilt.abcl)
    for dep in a["dependencies"]:
        assert dep["ref"] in refs and set(dep["dependsOn"]) <= refs
    fsw = [c for c in a["components"] if c["type"] == "firmware"]
    assert len(fsw) == 1 and fsw[0]["version"] == "1.0.0"


def test_cyclonedx_validates_against_the_1_6_schema():
    try:
        from cyclonedx.schema import SchemaVersion
        from cyclonedx.validation.json import JsonStrictValidator
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"cyclonedx-python-lib[json-validation] not installed: {e}")
    res = run_handover(EXAMPLES / HO)
    try:
        err = JsonStrictValidator(SchemaVersion.V1_6).validate_str(res.files["cyclonedx.json"])
    except Exception as e:  # noqa: BLE001 - missing optional validator dependency
        pytest.skip(f"validator unavailable: {e}")
    assert err is None, err
    json.loads(res.files["cyclonedx.json"])
    yaml.safe_load(res.files["ait_integration_status.yaml"])
