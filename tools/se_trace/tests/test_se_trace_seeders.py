"""se_trace seeders: SpaceCDF roll-up, dvbud lines and ait_kit evidence to se_trace inputs."""
import pytest
import yaml

from c2o_se_trace import cases, model, seeders

ROLLUP = {"gate": "pdr", "mass": {"limit_kg": 12.0, "limit_source": "cds:6U", "harness_kg": 0.247, "units": [
    {"name": "Imager", "quantity": 1, "cbe": 1.1, "category": "C", "category_from": "trl"},
    {"name": "Reaction wheel", "quantity": 4, "cbe": 0.46, "category": "B", "category_from": "trl"}]}}


def test_mass_budget_from_spacecdf_runs_in_se_trace(tmp_path):
    doc, rows = seeders.mass_budget_from_spacecdf(ROLLUP, title="t", propellant="0.378 kg")
    assert doc["allocation"]["value"] == "12 kg" and doc["snapshots"] == [{"review": "PDR", "phase": "B"}]
    assert [i["name"] for i in doc["items"]] == ["Imager", "Reaction wheel x4", "harness (SpaceCDF estimate)"]
    assert doc["items"][1]["cbe"] == "0.46 kg" and doc["items"][1]["category"] == {"B": "B"}
    assert {"output": "rollup.mass.limit_kg", "value": 12.0, "unit": "kg", "into": "allocation.value"} in rows
    p = tmp_path / "mass.yaml"
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    res = cases.run_case(p)
    assert res.passed and len(res.checks) == 1                 # 1.807 kg CBE against 12 kg
    with pytest.raises(ValueError):
        seeders.mass_budget_from_spacecdf({"mass": {"units": []}}, title="t")


def test_dv_budget_from_dvbud_runs_in_se_trace(tmp_path):
    lines = [{"name": "Drag make-up, 2 years", "dv_m_s": 15.1138}, {"name": "End-of-life disposal", "dv_m_s": 35.6},
             {"name": "Eccentricity control", "dv_m_s": 1.6165}]
    doc, rows = seeders.dv_budget_from_dvbud(lines, title="t", capability_m_s=354.33, capability_source="dvbud")
    assert [i["class"] for i in doc["items"]] == ["maintenance", "calculated", "maintenance"]
    assert doc["items"][0]["value"] == "15.11 m/s" and doc["capability"]["value"] == "354.3 m/s"
    assert rows[-1]["into"] == "capability.value"
    p = tmp_path / "dv.yaml"
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    assert cases.run_case(p).passed
    with pytest.raises(ValueError):
        seeders.dv_budget_from_dvbud([{"name": "x"}], title="t", capability_m_s=1, capability_source="s")


AIT = {"schema": "c2o.ait_kit.evidence/1", "report": "TR-AIT-EPS-001B", "run_id": "RUN-7",
       "procedure": "AIT-EPS-001B v1.0", "synthetic": True, "items": [
           {"requirement": "R-EPS-BUS", "method": "T", "verdict": "verified",
            "evidence": {"procedure": "AIT-EPS-001B v1.0", "run_id": "RUN-7", "steps": ["1.2", "2.1"]}},
           {"requirement": "R-EPS-SA", "method": "T", "verdict": "incomplete", "evidence": {}},
           {"requirement": "R-EPS-HTR", "method": "T", "verdict": "failed", "evidence": {"steps": ["7.1"]}}]}


def test_evidence_from_ait_kit_loads_in_se_trace(tmp_path):
    doc, rows = seeders.evidence_from_ait_kit(AIT, requirement_map={"R-EPS-BUS": "IR-EPS-001"},
                                              configuration_tag="eosat1-AR")
    ev = doc["evidence"]
    assert [(e["requirement"], e["result"]) for e in ev] == [("IR-EPS-001", "pass"), ("R-EPS-HTR", "fail")]
    assert ev[0]["kind"] == "test" and ev[0]["model"] == "PFM" and "RUN-7" in ev[0]["document"]
    assert ev[0]["note"].startswith("as-run data marked synthetic") and len(rows) == 2
    p = tmp_path / "evidence.yaml"
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    loaded = model.load_evidence(p)
    assert [e.result for e in loaded] == ["pass", "fail"]
    with pytest.raises(ValueError):
        seeders.evidence_from_ait_kit({"schema": "c2o.se_trace.evidence/1"})
