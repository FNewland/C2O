"""Case files, CLI, EOSAT-1 examples (books/S4 numbers), French output, data manifest, benchmarks."""
import hashlib
import json

import pytest
import yaml

from adcsbud_helpers import BENCH, EXAMPLES, PKG
from c2o_core import bench
from c2o_adcsbud import cli
from c2o_adcsbud.cases import CaseError, run_case


@pytest.mark.parametrize("path", sorted(BENCH.glob("*.yaml")), ids=lambda p: p.stem)
def test_benchmark_file(path):
    r = bench.Benchmark.from_yaml(path).run()
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"


def test_every_method_has_a_benchmark_or_is_labelled():
    cases = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in BENCH.glob("*.yaml")]
    published = {c["method"] for c in cases if c["status"] == "V"}
    assert {"c2o_adcsbud.torques:aero_torque_circular", "c2o_adcsbud.torques:srp_torque",
            "c2o_adcsbud.torques:magnetic_torque", "c2o_adcsbud.mtq:dipole_needed",
            "c2o_adcsbud.pointing:periodic_window_change"} <= published
    from c2o_adcsbud.cases import METHODS_ESTIMATE
    assert METHODS_ESTIMATE == {"gravity_gradient", "momentum", "wheels", "slew", "stability"}


def test_disturbances_example(repo):
    r = run_case(EXAMPLES / "eosat1_disturbances.yaml")
    d = r.data
    assert r.passed
    assert round(d["gravity_gradient"], 10) == pytest.approx(2.198e-7)
    assert d["aerodynamic"] == pytest.approx(2.291e-7, abs=5e-11)
    assert d["solar_pressure"] == pytest.approx(1.158e-7, abs=5e-11)
    assert d["magnetic"] == pytest.approx(5.532e-7, abs=5e-11)
    assert d["total"] == pytest.approx(1.118e-6, abs=5e-10)
    assert d["gg_comment_formula_Nm"] == pytest.approx(4.396e-7, abs=5e-11)      # B2: 2x
    m = d["momentum_per_orbit"]
    assert round(m["bound_rss_x_period_Nms"] * 1e3, 2) == 3.67                    # H4
    assert round(m["aero_secular_per_orbit_Nms"] * 1e3, 2) == 1.30
    assert round(m["magnetic_cyclic_amplitude_Nms"] * 1e3, 2) == 0.25
    dc = {x["name"][-3:]: x for x in d["density_cases"]}                           # WE4.4
    assert dc[" 70"]["aero_torque_Nm"] == pytest.approx(8.732e-9, abs=5e-12)
    assert dc["140"]["aero_torque_Nm"] == pytest.approx(5.370e-8, abs=5e-11)
    assert dc["200"]["aero_torque_Nm"] == pytest.approx(1.276e-7, abs=5e-11)
    assert round(dc["140"]["aero_momentum_per_orbit_Nms"] * 1e3, 3) == 0.304
    assert r.status["gravity_gradient"] == "engineering estimate"


def test_momentum_examples(repo):
    s = run_case(EXAMPLES / "eosat1_momentum_sim.yaml")
    assert s.data["per_source"]["total"]["h_end_Nms"] * 1e3 == pytest.approx(1.7529, abs=2e-4)
    assert s.data["growth_per_orbit_Nms"] * 1e3 == pytest.approx(0.584, abs=0.002)
    assert round(s.data["orbits_to_threshold"]) == 72 and round(s.data["days_to_threshold"], 1) == 4.7
    w = run_case(EXAMPLES / "eosat1_momentum_worst.yaml")
    assert w.data["per_source"]["total"]["h_end_Nms"] * 1e3 == pytest.approx(3.8860, abs=2e-4)
    assert w.data["growth_per_orbit_Nms"] * 1e3 == pytest.approx(1.295, abs=0.002)


def test_actuators_example_and_exit_code(repo, tmp_path):
    r = run_case(EXAMPLES / "eosat1_actuators.yaml")
    w = r.data["wheels"]
    assert [round(x * 1e3, 1) for x in w["envelope_xyz_Nms"]] == [73.4, 73.4, 59.9]
    assert round(w["inscribed_Nms"] * 1e3, 1) == 46.4
    assert [round(x * 1e3, 1) for x in w["trigger_xyz_Nms"]] == [35.3, 35.3, 28.9]
    assert round(w["trigger_worst_Nms"] * 1e3, 1) == 18.9
    iv = r.data["desaturation_interval"]
    assert [round(x["orbits"], 1) for x in iv] == [5.1, 7.9, 14.5]                # WE6.1
    m = r.data["magnetorquers"]
    assert round(m["dump_time_lower_bound_s"]) == 417 and round(m["desat_gain_over_2n"], 2) == 0.91
    sl = r.data["slews"][0]
    assert round(sl["peak_momentum_Nms"] * 1e3, 2) == 1.31 and round(sl["accel_time_s"], 2) == 0.27
    th = r.data["thrust"]
    # Iodine thruster (2026-12): 0.8 mN at the 5 mm offset, one 0.078 m/s arc.
    # S4-DR-05 (a 5.72 m/s chemical burn overfilled the Y envelope) no longer
    # applies: the arc stores 4.8 mN m s, 6.6 % of the envelope.
    assert th["torque_Nm"] == pytest.approx(4.0e-6)
    assert round(th["angular_impulse_Nms"] * 1e3, 2) == 4.83 and round(th["ratio_to_envelope"], 3) == 0.066
    assert round(th["burn_time_s"]) == 1207 and round(th["max_offset_m"] * 1e3, 1) == 53.2
    assert r.passed
    assert cli.main(["actuators", "--input", str(EXAMPLES / "eosat1_actuators.yaml"), "--out", str(tmp_path)]) == 0
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_adcsbud" in text and "wheel momentum envelope Z" in text


def test_pointing_example(repo):
    r = run_case(EXAMPLES / "eosat1_pointing.yaml")
    b = r.data["FINE cross-boresight"]
    assert b["AKE"]["sigma"] == pytest.approx(22.60, abs=0.005)
    assert b["AKE"]["radial"] / 3600 == pytest.approx(0.0266, abs=5e-5)
    assert b["APE"]["total"] / 3600 == pytest.approx(0.0240, abs=5e-5)
    assert b["APE"]["radial"] / 3600 == pytest.approx(0.0339, abs=5e-5)
    st = r.data["stability"]
    assert st["deadband RSS torque"]["drift_in_window"] == pytest.approx(31.4, abs=0.05)
    assert st["deadband aero torque"]["drift_in_window"] == pytest.approx(11.1, abs=0.05)
    assert st["imbalance 2 arcsec allocation"]["dynamic_kgm2"] * 1e9 == pytest.approx(1454, abs=1)
    assert st["rate_gate_motion"] == pytest.approx(151.2, abs=0.05)
    assert r.passed


def test_plot_and_formats(repo, tmp_path, capsys):
    assert cli.main(["momentum", "--input", str(EXAMPLES / "eosat1_momentum_sim.yaml"), "--out", str(tmp_path),
                     "--plot", "--format", "json"]) == 0
    assert json.loads((tmp_path / "momentum_result.json").read_text(encoding="utf-8"))["passed"]
    assert list(tmp_path.glob("adcsbud_momentum*.png"))
    assert cli.main(["disturbances", "--input", str(EXAMPLES / "eosat1_disturbances.yaml"), "--format", "yaml",
                     "--out", str(tmp_path), "--plot"]) == 0
    assert list(tmp_path.glob("adcsbud_disturbances*.png"))


def test_french_output(repo, capsys):
    cli.main(["pointing", "--input", str(EXAMPLES / "eosat1_pointing.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Écart-type" in out and "conforme à l'exigence" in out
    cli.main(["actuators", "--input", str(EXAMPLES / "eosat1_actuators.yaml"), "--lang", "fr"])
    assert "estimation d'ingénierie" in capsys.readouterr().out


def test_french_catalogue_complete():
    en = yaml.safe_load((PKG / "src/c2o_adcsbud/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_adcsbud/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    import re
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_unknown_key_and_bare_number_refused(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("schema: c2o.adcsbud.pointing/1\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.adcsbud.actuators/1\nslews:\n  - {angle: 30, inertia: \"0.1 kg m2\", torque: \"1 mN m\"}\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.adcsbud.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not one of"):
        run_case(p)


def test_quick_commands(capsys):
    assert cli.main(["field", "--alt", "513 km", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["b_pole_uT"] == pytest.approx(49.48, abs=0.01)
    assert cli.main(["envelope", "--elevation", "30 deg", "--capacity", "29.95 mNms", "--bias", "6.535 mNms",
                     "--format", "json"]) == 0
    assert round(json.loads(capsys.readouterr().out)["trigger_worst_Nms"] * 1e3, 1) == 18.9
    assert cli.main(["slew", "--angle", "30 deg", "--inertia", "0.15 kg m2", "--torque", "4.9 mN m",
                     "--rate-max", "0.5 deg/s", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["time_s"] == pytest.approx(60.27, abs=0.01)
    assert cli.main(["validate"]) == 0
    assert cli.main(["data"]) == 0


def test_data_manifest_sha256():
    man = yaml.safe_load((PKG / "src/c2o_adcsbud/data/MANIFEST.yaml").read_text(encoding="utf-8"))
    for e in man["tables"].values():
        data = (PKG / "src/c2o_adcsbud/data" / e["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == e["sha256"], e["file"]


def test_eosat1_config_untouched(repo):
    """The loader is read-only: running every example leaves sim/configs/eosat1 unchanged."""
    root = repo / "sim" / "configs" / "eosat1"
    before = {p: p.stat().st_mtime_ns for p in root.rglob("*.yaml")}
    for case in EXAMPLES.glob("*.yaml"):
        run_case(case)
    assert before == {p: p.stat().st_mtime_ns for p in root.rglob("*.yaml")}


def test_validation_document(repo, tmp_path):
    out = tmp_path / "VALIDATION.md"
    assert cli.main(["validate", "--report", "md", "--write", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert "FAIL" not in text and "## 3. EOSAT-1 numbers" in text and "engineering estimate" in text
