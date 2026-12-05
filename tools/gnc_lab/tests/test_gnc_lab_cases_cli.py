"""Case files, CLI, EOSAT-1 references, i18n, licence boundary, data, SpaceCDF Phase A case."""
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pytest
import yaml

import gnc_lab_testutil  # noqa: F401
from gnc_lab_testutil import EXAMPLES, PKG
from c2o_gnc_lab import cli
from c2o_gnc_lab.caseio import CaseError
from c2o_gnc_lab.cases import run_case


def _variant(tmp_path, name, **changes):
    doc = yaml.safe_load((EXAMPLES / name).read_text(encoding="utf-8"))
    for path, val in changes.items():
        d = doc
        ks = path.split(".")
        for k in ks[:-1]:
            d = d[k]
        d[ks[-1]] = val
    p = tmp_path / name
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return p


def test_attitude_example(repo, capsys):
    assert cli.main(["attitude", "--input", str(EXAMPLES / "eosat1_attitude.yaml"), "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["method_status"]["wahba_covariance"] == "benchmarked"
    r = d["result"]
    assert r["covariance_diag_arcsec2"][0] == pytest.approx(1565, abs=1)
    assert [round(x["rss_deg"], 2) for x in r["triad"]] == [3.46, 6.00, 16.41]      # S4 Table 7.1
    assert [round(x, 2) for x in r["trackers"]["fused_sigma_arcsec"]] == [4.24, 5.82, 9.79]   # S4 WE7.3


def test_estimator_example(repo, tmp_path):
    p = _variant(tmp_path, "eosat1_estimator.yaml", **{"nees.runs": 20, "nees.duration": "600 s"})
    r = run_case(p)
    assert r.passed
    ss = r.data["steady_state"]
    assert round(ss["NOMINAL"]["prior_cross_arcsec"], 2) == 8.13 and round(ss["NOMINAL"]["post_cross_arcsec"], 2) == 7.29
    assert round(ss["NOMINAL"]["knowledge_3sigma_deg"], 4) == 0.0143
    assert round(ss["FINE_POINT"]["knowledge_3sigma_deg"], 4) == 0.0125
    assert round(ss["NOMINAL"]["bias_sigma_deg_h"], 3) == 0.083
    assert round(r.data["coast"][-1]["sigma_axis_deg"], 3) == 0.085 and round(r.data["coast"][-1]["three_sigma_total_deg"], 3) == 0.442
    assert any(row.kind == "calculated" for row in r.rows)        # benchmarked method


def test_magcal_example(repo):
    r = run_case(EXAMPLES / "eosat1_magcal.yaml")
    assert r.passed
    s = r.data["sigma_nT"]
    assert s[1] > 10 * max(s[0], s[2])                 # Y poorly observed over one nadir orbit (WE5.1)
    assert r.data["body_field_rms_nT"][1] == pytest.approx(1103, rel=0.01)   # S4 WE5.1: 1103 nT
    assert all(row.kind == "estimated" for row in r.rows)


def test_control_example(repo, tmp_path):
    out = tmp_path / "o"
    assert cli.main(["control", "--input", str(EXAMPLES / "eosat1_control.yaml"), "--out", str(out), "--plot"]) == 0
    r = run_case(EXAMPLES / "eosat1_control.yaml")
    nom = r.data["loops"]["NOMINAL"]["axes"][1]
    assert (round(nom["omega_eff"], 4), round(nom["zeta_eff"], 3)) == (0.0566, 0.495)
    pm = {m: round(r.data["loops"][m]["axes"][1]["phase_margin_delay_deg"], 1) for m in ("NOMINAL", "FINE_POINT", "SLEW", "DESAT")}
    assert pm == {"NOMINAL": 48.3, "FINE_POINT": 47.9, "SLEW": 56.2, "DESAT": 49.9}
    assert r.data["bdot"]["simulated_exit_s"] == pytest.approx(4086, abs=1)
    assert round(r.data["bdot"]["closed_form"]["t_total_s"]) == 2279
    assert round(r.data["desat"]["planar"]["time_s"]) == 1386
    text = (out / "NUMBERS.md").read_text(encoding="utf-8")
    assert "c2o_gnc_lab" in text and "engineering estimate" in text
    assert list(out.glob("*.png"))


def test_fine_point_verification(repo, tmp_path):
    pc = (EXAMPLES / "../../../adcsbud/examples/eosat1/eosat1_pointing.yaml").resolve()
    p = _variant(tmp_path, "eosat1_fine_point.yaml", **{"monte_carlo.runs": 3, "run.duration": "900 s",
                                                        "run.settle": "300 s", "verification.pointing_case": str(pc)})
    r = run_case(p)
    assert r.passed
    v = r.data["verification"]
    assert any("APE" in c["name"] for c in v["adcsbud_checks"])
    assert v["empirical"]["passed"]
    # the knowledge error is close to the books/S4 Ch 11 estimator line (4.81 arcsec)
    assert 3.0 < r.data["knowledge_sigma_arcsec"][0] < 6.5
    # the replaced line is in the adcsbud result
    lines = v["adcsbud"]["FINE cross-boresight"]["APE"]["lines"]
    assert any("gnc_lab Monte Carlo" in ln["name"] for ln in lines)
    assert not any(ln["name"].startswith("Control error (FINE_POINT)") for ln in lines)


def test_od_examples(repo, tmp_path):
    p = _variant(tmp_path, "eosat1_od_gnss.yaml", **{"measurements.duration": "3 h", "monte_carlo.runs": 6})
    r = run_case(p, out_dir=tmp_path / "out")
    assert r.passed
    assert r.data["manoeuvre"]["mean_a_m"] / 1e3 == pytest.approx(6868.9, abs=0.5)
    h = yaml.safe_load((tmp_path / "out" / "manoeuvre_handoff.yaml").read_text(encoding="utf-8"))
    assert h["schema"] == "c2o.gnc_lab.manoeuvre_handoff/1" and len(h["manoeuvres"]) == 8      # 0.60 m/s in 0.078 m/s iodine arcs
    assert max(b["delta_v_m_s"] for b in h["manoeuvres"]) <= 0.078
    assert h["delta_v_total_m_s"] == pytest.approx(r.data["manoeuvre"]["delta_v_total_m_s"])
    # T9 dvbud reads the generated blow-down case (when the dvbud package is present)
    dv_case = tmp_path / "out" / "dvbud_blowdown.yaml"
    assert yaml.safe_load(dv_case.read_text(encoding="utf-8"))["schema"] == "c2o.dvbud.blowdown/1"
    dvb = (gnc_lab_testutil.PKG.parent / "dvbud" / "src")
    if dvb.is_dir():
        import sys
        sys.path.insert(0, str(dvb))
        dvc = pytest.importorskip("c2o_dvbud.cases")
        out = dvc.run_case(dv_case)
        assert len(out.data["burn_times"]) == 8 and out.passed
        assert out.data["system"]["type"].startswith("electric")
        assert out.data["burn_times"][0]["t_blowdown_s"] == pytest.approx(1167, rel=0.02)   # ~19.5 min per arc
    p2 = _variant(tmp_path, "eosat1_od_range.yaml", **{"measurements.duration": "6 h"})
    r2 = run_case(p2)
    assert r2.passed and r2.data["n_measurements"] > 100


def test_unknown_key_and_bare_number_refused(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text("schema: c2o.gnc_lab.control/1\ninertia_kgm2: [[1,0,0],[0,1,0],[0,0,1]]\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.gnc_lab.control/1\ninertia_kgm2: [[1,0,0],[0,1,0],[0,0,1]]\ndelay: 0.75\n"
                 "modes: {NOMINAL: {omega_n_rad_s: 0.04, zeta: 0.7}}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.gnc_lab.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown schema"):
        run_case(p)


def test_quick_commands_and_validate(capsys, tmp_path):
    assert cli.main(["gains", "--inertia", "0.180,0.150,0.060", "--wn", "0.04", "--zeta", "0.7",
                     "--delay", "0.75 s", "--format", "json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert rows[1]["kp"] == pytest.approx(4.8e-4) and round(rows[1]["delay_margin_s"], 1) == 11.8
    assert cli.main(["riccati", "--arw", "0.001 deg/rt(s)", "--meas", "16.4317 arcsec", "--bias", "2.8e-5 deg/s",
                     "--tau", "1800 s"]) == 0
    assert "8.13" in capsys.readouterr().out
    w = tmp_path / "VALIDATION.md"
    assert cli.main(["validate", "--write", str(w)]) == 0
    text = w.read_text(encoding="utf-8")
    assert "Markley" in text and "NIST" in text and "## 2. Independent-route checks" in text


def test_french_output(capsys):
    cli.main(["control", "--input", str(EXAMPLES / "eosat1_control.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Marge de phase" in out


def test_french_catalogue_complete():
    en = yaml.safe_load((PKG / "src/c2o_gnc_lab/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_gnc_lab/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    used = set()
    for f in (PKG / "src/c2o_gnc_lab").glob("*.py"):
        text = f.read_text(encoding="utf-8")
        used |= {"gnc_lab." + k for k in re.findall(r'_t\("([A-Za-z_0-9.]+)"', text)}
        used |= set(re.findall(r'"(gnc_lab\.[A-Za-z_0-9.]+)"', text))
    assert used - set(en) == set(), used - set(en)


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_gnc_lab").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_data_manifest():
    man = yaml.safe_load((PKG / "src/c2o_gnc_lab/data/MANIFEST.yaml").read_text(encoding="utf-8"))
    for f in man["files"]:
        data = (PKG / "src/c2o_gnc_lab/data" / f["name"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == f["sha256"], f["name"]


def test_spacecdf_phase_a_limiting_case(repo):
    """TOOL_MAP section 0 rule. SpaceCDF Phase A (spacecdf_common.physics.aocs, MIT) allocates
    pointing knowledge = 0.3 x the pointing requirement for a wheel-based AOCS and picks star
    trackers and gyros below 0.1 deg. At EOSAT-1's APE 0.10 deg the Phase B estimator must
    meet that allocation with the sensors Phase A chose."""
    aocs = pytest.importorskip("spacecdf_common.physics.aocs")
    res = aocs.compute_aocs_design(513.0, 12.0, required_pointing_deg=0.099)
    assert any(s.startswith("star_tracker") for s in res.sensors) and "gyroscope" in res.sensors
    from c2o_gnc_lab import mekf as M
    from c2o_gnc_lab.quat import ARCSEC, DEG
    sm = M.measurement_sigma(6 * ARCSEC, 1, (3 ** 2 + 15 ** 2) ** 0.5 * ARCSEC)
    c = M.steady_state_axis(0.001 * DEG, sm, 1.0, sigma_b=2.8e-5 * DEG, tau=1800.0).prior_angle
    r = M.steady_state_axis(0.001 * DEG, M.measurement_sigma(40 * ARCSEC, 1, (3 ** 2 + 15 ** 2) ** 0.5 * ARCSEC),
                            1.0, sigma_b=2.8e-5 * DEG, tau=1800.0).prior_angle
    k3 = 3 * np.sqrt(2 * c * c + r * r) / DEG
    assert k3 <= res.pointing_knowledge_deg
