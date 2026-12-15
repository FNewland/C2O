"""The measured-conductance flag (finding TN-02, owner ruling 9 of 15 December 2026): a case-level
joints map, thermal classes T0 to T4 as data, a design-review finding when a board-to-structure
conductance is above the measured range, and EOSAT-1 unchanged at 0.6 W/K."""
from pathlib import Path

import pytest
import yaml

from c2o_thermnet import cli
from c2o_thermnet.cases import CaseError, run_case, thermal_classes
from c2o_thermnet.environment import DATA

PKG = Path(__file__).resolve().parents[1]
WE63 = PKG / "examples" / "eosat1" / "eosat1_we63_nominal.yaml"

NET = """schema: c2o.thermnet.network/1
network:
  nodes:
    - {name: structure, capacitance_j_per_k: 2000, initial_c: 10}
    - {name: board, capacitance_j_per_k: 100, initial_c: 10}
  conductors:
    - {a: board, b: structure, g_w_per_k: 0.6}
  surfaces:
    - {node: structure, area_m2: 0.06, alpha: 0.3, epsilon: 0.8, normal: [1, 0, 0]}
    - {node: structure, area_m2: 0.06, alpha: 0.3, epsilon: 0.8, normal: [-1, 0, 0]}
"""
CASE = """schema: c2o.thermnet.orbit/1
network: net.yaml
orbit: {altitude: "500 km", earth_radius: "6378.137 km", period: "5677 s", beta: "0 deg", n_phase: 90}
environment: nominal
attitude: nadir
wings: false
analysis: steady
loads: {board: "2 W"}
JOINTS
"""


def _run(tmp_path, joints):
    (tmp_path / "net.yaml").write_text(NET, encoding="utf-8")
    p = tmp_path / "case.yaml"
    p.write_text(CASE.replace("JOINTS", joints), encoding="utf-8")
    return run_case(p)


def test_classes_are_data_with_capacities_marked_estimates():
    cl = thermal_classes()
    assert list(cl) == ["T0", "T1", "T2", "T3", "T4"]
    assert cl["T0"]["measured_range_w_per_k"] == [0.0125, 0.05]
    assert all(c["capacity_status"] == "estimate" and c["definition"] for c in cl.values())
    man = yaml.safe_load((DATA / "MANIFEST.yaml").read_text(encoding="utf-8"))["tables"]["thermal_classes"]
    import hashlib
    assert man["sha256"] == hashlib.sha256((DATA / "thermal_classes.yaml").read_bytes()).hexdigest()


def test_eosat1_keeps_its_value_and_records_the_finding(capsys):
    res = run_case(WE63)
    assert res.passed
    link = [c for c in res.data["links"]["conductive"] if set(c[:2]) == {"obc", "structure"}][0]
    assert link[2] == 0.6                                          # tcs.yaml value, solved as configured
    assert res.scalars["obc.mean_c"] == pytest.approx(15.285, abs=0.005)   # the case's own expect row
    f = res.data["findings"]
    assert [x["link"] for x in f] == ["obc-structure"] and f[0]["code"] == "joint_above_measured"
    assert f[0]["configured_w_per_k"] == 0.6 and f[0]["measured_range_w_per_k"] == [0.0125, 0.05]
    assert f[0]["load_w"] == 3.0 and f[0]["conduction_rise"]["configured_k"] == pytest.approx(5.0)
    assert f[0]["conduction_rise"]["at_range_high_k"] == pytest.approx(60.0)
    # the two T2 joints (0.8 and 1.0 W/K) are inside 0.21 to 1.04 W/K: named, no finding
    assert {j["link"]: j["class"] for j in res.data["joints"]} == {
        "obc-structure": "T0", "ttc-structure": "T2", "aocs-structure": "T2"}
    assert not any("joint" in str(c.name) for c in res.checks)     # a finding, never a check
    cli.main(["run", "--input", str(WE63), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Constats de revue de conception" in out and "dépasse la plage mesurée" in out


def test_limits_read_by_reference_equal_the_configuration(repo):
    cfg = yaml.safe_load((repo / "sim/configs/eosat1/subsystems/tcs.yaml").read_text(encoding="utf-8"))
    warn = cfg["event_thresholds"]["temperature_warning"]
    lim = run_case(WE63).data["limits_c"]
    assert [lim["obc"]["low"], lim["obc"]["high"]] == warn["obc"] == [-10.0, 50.0]
    assert [lim["battery"]["low"], lim["battery"]["high"]] == warn["battery"]


def test_warning_and_measured_default_on_a_new_design(tmp_path):
    plain = _run(tmp_path, "")
    assert "findings" not in plain.data
    flagged = _run(tmp_path, "joints: {board-structure: T0}")
    assert flagged.data["findings"][0]["code"] == "joint_above_measured"
    assert flagged.scalars == pytest.approx(plain.scalars)          # the flag changes no temperature
    quiet = _run(tmp_path, "joints: {structure-board: T4}")          # either order; no range, no finding
    assert quiet.data["findings"] == []
    meas = _run(tmp_path, "joints: {board-structure: {class: T0, conductance: measured}}")
    f = meas.data["findings"][0]
    assert f["code"] == "joint_default_measured" and f["used_w_per_k"] == 0.05
    dt_cfg = plain.data["steady"]["T_c"]["board"] - plain.data["steady"]["T_c"]["structure"]
    dt_meas = meas.data["steady"]["T_c"]["board"] - meas.data["steady"]["T_c"]["structure"]
    assert dt_cfg == pytest.approx(2 / 0.6, rel=1e-3) and dt_meas == pytest.approx(2 / 0.05, rel=1e-3)


@pytest.mark.parametrize("joints,msg", [
    ("joints: {board-panel: T0}", "no conductor"),
    ("joints: {board-structure: T9}", "unknown thermal class"),
    ("joints: {board-structure: {class: T1, conductance: measured}}", "no measured conductance range"),
    ("joints: {board-structure: {class: T0, conductance: guessed}}", "configured or measured"),
])
def test_joint_errors(tmp_path, joints, msg):
    with pytest.raises(CaseError, match=msg):
        _run(tmp_path, joints)
