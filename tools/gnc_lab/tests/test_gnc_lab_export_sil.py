"""Simulator export and the software-in-the-loop route."""
import math

import pytest
import yaml

import gnc_lab_testutil  # noqa: F401
from gnc_lab_testutil import EXAMPLES, I_CFG
from c2o_gnc_lab import export as X
from c2o_gnc_lab import sil as S
from c2o_gnc_lab.cases import run_case


def test_overlay_checks(repo):
    base = yaml.safe_load((repo / "sim/configs/eosat1/subsystems/aocs.yaml").read_text(encoding="utf-8"))
    good = X.overlay_from_design({"NOMINAL": {"omega_n_rad_s": 0.05, "zeta": 0.8}}, {"detumble_exit_rate_dps": 0.6},
                                 bdot_gain=6e5, desat_gain=0.003, sensors={"gyro": {"arw_dps_rtsec": 0.002}})
    assert X.check_overlay(good, base) == []
    assert X.check_overlay({"control": {"modes": {"HOVER": {"zeta": 1.0}}}}, base)
    assert X.check_overlay({"control": {"modes": {"NOMINAL": {"kp": 1.0}}}}, base)
    assert X.check_overlay({"control": {"transitions": {"detumble_rate": 1.0}}}, base)
    assert X.check_overlay({"magnetorquers": {"bdot_gain": 5e5}}, base)          # misspelt key
    assert X.check_overlay({"sensors": {"gyro": {"arw_dps_rtsec": "fast"}}}, base)
    merged = X.merge(base, good)
    assert merged["control"]["modes"]["NOMINAL"]["omega_n_rad_s"] == 0.05
    assert merged["control"]["modes"]["NOMINAL"]["power_w"] == base["control"]["modes"]["NOMINAL"]["power_w"]
    assert merged["magnetorquers"]["desaturation"]["timeout_s"] == base["magnetorquers"]["desaturation"]["timeout_s"]


def test_export_example_writes_files(repo, tmp_path):
    p = tmp_path / "e.yaml"
    doc = yaml.safe_load((EXAMPLES / "eosat1_export.yaml").read_text(encoding="utf-8"))
    doc.pop("sil")
    p.write_text(yaml.safe_dump(doc), encoding="utf-8")
    r = run_case(p, out_dir=tmp_path / "out")
    assert r.passed
    ov = yaml.safe_load((tmp_path / "out" / "aocs_overlay.yaml").read_text(encoding="utf-8"))
    assert ov["control"]["modes"]["FINE_POINT"]["zeta"] == 0.75
    assert r.data["gains_in_simulator"]["NOMINAL"]["kp"] == pytest.approx([5.76e-4, 4.80e-4, 1.92e-4])
    assert not (repo / "sim" / "configs" / "eosat1" / "aocs_overlay.yaml").exists()


def test_sil_detumble_against_simulator(repo, tmp_path):
    """The simulator's AOCS model, in a separate process, loads the exported aocs.yaml with its
    own schema and detumbles; gnc_lab's prediction with the same sensor pipeline agrees."""
    if not S.simulator_available(repo):
        pytest.skip("sim/ sources not present")
    pytest.importorskip("pydantic")
    r = run_case(EXAMPLES / "eosat1_export.yaml", out_dir=tmp_path / "out")
    sil = r.data["sil"]
    if "simulator_exit_s" not in sil:
        pytest.skip("simulator could not be run here")
    assert sil["simulator_loaded"] and r.passed
    assert sil["ratio"] == pytest.approx(1.0, abs=0.3)
    # a file the simulator refuses: the driver reports the schema error instead of crashing
    bad = tmp_path / "bad.yaml"
    base = yaml.safe_load((repo / "sim/configs/eosat1/subsystems/aocs.yaml").read_text(encoding="utf-8"))
    base["control"]["modes"]["HOVER"] = {"zeta": 1.0}
    bad.write_text(yaml.safe_dump(base), encoding="utf-8")
    out = S.run_simulator_detumble(repo, bad, [0.1, 0.1, 0.1], duration=10.0)
    assert out["loaded"] is False and "HOVER" in out["schema_error"]


def test_sil_prediction_ideal_equals_s4():
    p = S.predict_detumble(I_CFG, 5e5, 1.6, [14 * math.pi / 180 / math.sqrt(3)] * 3, ideal=True)
    assert p["t_exit_s"] == pytest.approx(4086, abs=1)
