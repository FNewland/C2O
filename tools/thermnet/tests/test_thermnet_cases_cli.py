"""Case files, CLI, i18n, data manifest, licence boundary, SpaceCDF Phase A limiting case."""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from thermnet_paths import EXAMPLES, PKG
from c2o_thermnet import cli
from c2o_thermnet.cases import CaseError, run_case


def test_orbit_cli_writes_numbers_and_export(tmp_path, capsys, repo):
    assert cli.main(["orbit", "--input", str(EXAMPLES / "eosat1_we63_nominal.yaml"), "--out", str(tmp_path),
                     "--plot"]) == 0
    out = capsys.readouterr().out
    assert "structure" in out and "**pass**" in out
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "structure orbit mean" in text and "c2o_thermnet" in text and "energy closure" in text
    assert (tmp_path / "network_esatan.txt").read_text(encoding="utf-8").startswith("# EOSAT-1")
    assert list(tmp_path.glob("*.png"))


def test_json_and_french(capsys, repo):
    assert cli.main(["run", "--input", str(EXAMPLES / "eosat1_h3_face_fluxes.yaml"), "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and d["scalars"]["q_abs_total_w"] == pytest.approx(62.652, abs=0.001)
    cli.main(["viewfactor", "--input", str(EXAMPLES / "eosat1_viewfactors.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "estimation d'ingénierie" in out and "réciprocité" in out


def test_exit_status_on_failed_margin(tmp_path, repo):
    p = tmp_path / "c.yaml"
    case = yaml.safe_load((EXAMPLES / "eosat1_we63_nominal.yaml").read_text(encoding="utf-8"))
    case.pop("export")
    case["network"] = str(EXAMPLES / "networks" / "s2_tcs_network.yaml")      # the copy sits in tmp_path
    case["uncertainty"] = "10 K"           # battery min +5 C - 10 K is below 0 C: the case must fail
    p.write_text(yaml.safe_dump(case), encoding="utf-8")
    assert cli.main(["orbit", "--input", str(p)]) == 1


def test_bare_units_and_unknown_keys_refused(tmp_path):
    p = tmp_path / "a.yaml"
    p.write_text("schema: c2o.thermnet.orbit/1\nnetwork: eosat1\norbit: {beta: -30}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.thermnet.orbit/1\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.thermnet.viewfactor/1\nitems: [{type: parallel_rectangles, a: 1, b: 1, c: 1}]\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.thermnet.other/1\n", encoding="utf-8")
    with pytest.raises(CaseError):
        run_case(p)


def test_custom_network_file(tmp_path):
    (tmp_path / "net.yaml").write_text("""schema: c2o.thermnet.network/1
source: two-plate test network
network:
  nodes:
    - {name: box, capacitance_j_per_k: 2000, initial_c: 20}
    - {name: rad, mass_kg: 0.2, cp_j_per_kg_k: 900, initial_c: 20}
  surfaces:
    - {node: rad, normal: [0, 0, -1], area_m2: 0.05, alpha: 0.2, epsilon: 0.9}
  conductors:
    - {a: box, b: rad, g_w_per_k: 2.0}
  radiative: []
  heater_nodes: {htr: box}
heaters:
  - {name: htr, power_w: 5, on_temp_c: 0, off_temp_c: 5}
""", encoding="utf-8")
    (tmp_path / "case.yaml").write_text("""schema: c2o.thermnet.orbit/1
network: net.yaml
orbit: {altitude: "600 km", earth_radius: "6378.137 km", period: "96.7 min", beta: "0 deg", n_phase: 360}
environment: {solar_flux: "1361 W/m2", albedo: 0.3, olr: "237 W/m2"}
array: none
loads: {box: "4 W"}
heaters:
  - {name: htr, node: box, power: "5 W", on_temp: "0 degC", off_temp: "5 degC"}
analysis: both
sensitivity: {delta: 0.2, params: [alpha, G], nodes: [box]}
heater_sizing:
  - {node: box, heater: htr, target: "0 degC"}
""", encoding="utf-8")
    r = run_case(tmp_path / "case.yaml")
    assert r.passed and "sensitivity" in r.data and r.data["heater_sizing"][0]["authority_K"] == pytest.approx(2.5)
    # periodic mean and steady orbit-average differ only by the T^4 nonlinearity (a few tenths of a K)
    assert abs(r.scalars["box.mean_c"] - r.scalars["box.steady_c"]) < 1.0


def test_quick_commands(capsys, repo):
    assert cli.main(["vf", "perpendicular", "1 m", "1 m", "1 m"]) == 0
    assert "0.2000" in capsys.readouterr().out
    assert cli.main(["environments"]) == 0
    assert "TM-2001-211221" in capsys.readouterr().out
    assert cli.main(["network", "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    # live tcs.yaml (iodine thruster: prop node 600 J/K on 1.0 W/K) against the network S2 prints
    assert d["nodes"] == 16 and d["eigen"]["stiffness_ratio"] == pytest.approx(100, abs=1)
    assert cli.main(["network", "--format", "json", "--input",
                     str(EXAMPLES / "networks" / "s2_tcs_network.yaml")]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["nodes"] == 16 and d["eigen"]["stiffness_ratio"] == pytest.approx(111, abs=1)   # S2 S7
    assert cli.main(["export"]) == 0
    assert "$CONDUCTORS" in capsys.readouterr().out


def test_validate_writes_report(tmp_path, capsys, repo):
    assert cli.main(["validate", "--write", str(tmp_path / "V.md")]) == 0
    v = (tmp_path / "V.md").read_text(encoding="utf-8")
    assert "| Case | Expected |" in v and "Howell C-14" in v.split("## 2.")[0]
    assert "Independent-route checks" in v and "SATMO" in v and "engineering estimate" in v
    committed = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    # the committed VALIDATION.md is this report (only the run line may differ)
    strip = lambda s: [l for l in s.splitlines() if not l.startswith("Generated by")]   # noqa: E731
    assert strip(committed) == strip(v)


def test_i18n_catalogues_complete():
    en = yaml.safe_load((PKG / "src/c2o_thermnet/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_thermnet/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    used = set()
    for p in (PKG / "src/c2o_thermnet").glob("*.py"):
        s = p.read_text(encoding="utf-8")
        used |= {f"thermnet.{k}" for k in re.findall(r'Msg\("([a-z_.]+)"', s)}
        used |= set(re.findall(r'"(thermnet\.[a-z_.]+)"', s))
    assert used - {"thermnet.status"} <= set(en), sorted(used - set(en))
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_data_manifest():
    d = PKG / "src/c2o_thermnet/data"
    m = yaml.safe_load((d / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert m["schema"] == "c2o.data_manifest/1"
    for name, e in m["tables"].items():
        assert hashlib.sha256((d / e["file"]).read_bytes()).hexdigest() == e["sha256"], name
        assert e["source"] and e["licence"]


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_thermnet").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
        assert "sim/packages" not in text.replace("sim/...", ""), path


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's Phase A single-node balance (physics/thermal.py, MIT) at its own inputs: the radiator it sizes
    holds T_max in the tool's steady solver, and its cold-case heater equals the tool's held-node power x margin."""
    sys.path.insert(0, str(repo / "design/packages/spacecdf-common/src"))
    try:
        from spacecdf_common.physics.thermal import compute_thermal_balance
    except ImportError:
        pytest.skip("spacecdf-common not importable")
    from c2o_thermnet.network import Network, Surface
    from c2o_thermnet.solver import steady
    kw = dict(internal_power_w=20.0, spacecraft_area_m2=0.6, radiator_emissivity=0.85, radiator_absorptivity=0.2,
              view_factor_earth=0.3, view_factor_sun=0.25, t_min_c=-10.0, t_max_c=40.0, heater_margin_factor=1.5)
    r = compute_thermal_balance(**kw)
    S, a, olr, A = 1361.0, 0.30, 237.0, kw["spacecraft_area_m2"]
    q_hot = S * 0.2 * 0.25 * A + S * a * 0.2 * 0.3 * A + olr * 0.85 * 0.3 * A
    net = Network(["sc"], np.array([1.0]), [], surfaces=[Surface("sc", r.radiator_area_m2, 0.0, 0.85, (0, 0, 1))])
    T = steady(net, np.array([q_hot]), np.array([20.0])).T[0]
    assert T - 273.15 == pytest.approx(r.hot_case_temp_c, abs=1e-6)
    cold = steady(net, np.array([olr * 0.85 * 0.3 * A]), np.array([0.3 * 20.0]), fixed={"sc": 263.15})
    assert 1.5 * max(0.0, cold.held_power["sc"]) == pytest.approx(r.cold_case_heater_w, rel=1e-9)
