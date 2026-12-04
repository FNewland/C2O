"""The tool reproduces books/D3 Chapter 15 (ch15_mmod.py, ch15_problems.py) through its own API.

The book scripts are read, never written: their functions are imported with bytecode writing
off, and their committed ``*.out.json`` results are compared with the tool's."""
import json
import math

import numpy as np
import pytest

from mmod_testutil import EXAMPLES, H_D3, I_D3, S_D3, YEAR_D3, load_book_module
from c2o_mmod import ble, debris, meteoroid, risk
from c2o_mmod._core import YEAR_S
from c2o_mmod.cases import run_case

D3 = "books/D3-space-environment/analysis"
REL = 5e-6        # D3 uses R = 6378.137 km in G and eta, SPENVIS/ECSS 6378 km: effect < 5e-6


@pytest.fixture(scope="module")
def book(repo):
    return json.loads((repo / D3 / "ch15_mmod.out.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def problems(repo):
    return json.loads((repo / D3 / "ch15_problems.out.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def m15(repo):
    return load_book_module(repo / D3 / "ch15_mmod.py", "_d3ch15")


def test_book_functions_agree(m15):
    m_g = np.logspace(-15, 1, 33)
    assert np.allclose(meteoroid.grun_flux(m_g * 1e-3) * YEAR_S, m15.grun(m_g), rtol=1e-12)
    d_cm = np.logspace(-3, 1, 41)
    assert np.allclose(meteoroid.mass_from_diameter(d_cm / 100) * 1e3, m15.met_mass_from_d(d_cm), rtol=1e-12)
    for h in (400.0, 505.8, 800.0):
        for t in (1995.0, 2011.0, 2027.0):
            got = debris.nasa90_flux(d_cm / 100, h * 1e3, I_D3, t, S_D3) * YEAR_S
            assert np.allclose(got, m15.nasa90(d_cm, h=h, t=t, S=S_D3), rtol=1e-12)
    G, xi, eta = m15.focus_and_shield(H_D3 / 1e3)
    assert meteoroid.focusing_factor(H_D3) == pytest.approx(G, rel=REL)
    assert meteoroid.shielding_mean(H_D3) == pytest.approx(xi, rel=REL)
    for t_cm, v, c, rho in [(0.15, 10.0, 1.0, 2.8), (0.1, 20.0, 0.3, 1.0), (0.4, 7.0, 0.7, 7.8)]:
        w = ble.Wall.of("al6061-t6", t_cm / 100)
        assert ble.critical_diameter(w, rho * 1e3, v * 1e3, c) * 100 == pytest.approx(m15.d_crit(t_cm, v, c, rho),
                                                                                    rel=1e-12)
        assert ble.penetration_depth(0.03, rho * 1e3, v * 1e3, c, w) * 100 == pytest.approx(
            m15.p_inf(3.0, v, c, rho), rel=1e-12)


def test_factors_and_reference_fluxes(book):
    assert meteoroid.focusing_factor(H_D3) == pytest.approx(book["G_focus"], rel=REL)
    assert meteoroid.shielding_mean(H_D3) == pytest.approx(book["xi_mean"], rel=REL)
    assert math.degrees(meteoroid.shielding_angle(H_D3)) == pytest.approx(book["eta_deg"], rel=REL)
    eta = math.radians(book["eta_deg"])
    normals = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1),
               "-Z": (0, 0, -1)}
    for f, n in normals.items():
        assert meteoroid.unblocked_fraction(n, eta, "grid") == pytest.approx(book["xi_face"][f], rel=1e-12)
        assert risk.debris_face_factor(n) == pytest.approx(book["debris_face_factor"][f], abs=1e-15)
    assert risk.wing_debris_factor() == pytest.approx(book["wing_debris_factor_per_side_pair"], rel=1e-15)
    for d in (0.01, 0.1, 1.0, 10.0):
        assert debris.nasa90_flux(d / 100, H_D3, I_D3, YEAR_D3, S_D3) * YEAR_S == pytest.approx(
            book[f"nasa90_tumbling_d{d:g}cm"], rel=1e-12)
        assert meteoroid.grun_flux_diameter(d / 100) * YEAR_S == pytest.approx(book[f"grun_plate_d{d:g}cm"],
                                                                               rel=1e-12)


def test_risk_example_reproduces_tables_15_1_and_15_2(book, problems):
    r = run_case(EXAMPLES / "eosat1_risk_d3.yaml")
    assert r.passed
    for t, b in book["by_thickness"].items():
        got = r.data["by_thickness"][t]
        assert got["N_total"] == pytest.approx(b["N_total"], rel=REL)
        assert got["PNP"] == pytest.approx(b["PNP"], rel=REL)
        assert got["dcrit_debris_normal_mm"] == pytest.approx(b["dcrit_debris_normal_mm"], rel=1e-12)
        assert got["dcrit_met_normal_mm"] == pytest.approx(b["dcrit_met_normal_mm"], rel=1e-12)
        for f, x in b["faces"].items():
            assert got["faces"][f]["debris"] == pytest.approx(x["debris"], rel=REL, abs=1e-15)
            assert got["faces"][f]["met"] == pytest.approx(x["met"], rel=REL)
    assert r.data["thickness_for_pnp_mm"]["0.99"] == pytest.approx(book["t_for_PNP_0p99_mm"], rel=1e-6)
    for d in ("0.1", "1"):
        w = r.data["wings"][f"impacts_ge_{d}mm"]
        b = book[f"wing_impacts_gt{d}mm"]
        assert w["debris"] == pytest.approx(b["debris"], rel=REL)
        assert w["met"] == pytest.approx(b["met"], rel=REL)
    assert r.data["A_eff_debris_m2"] == pytest.approx(book["A_eff_debris_m2"], rel=1e-12)
    for d, key in (("1", "0.1cm"), ("10", "1cm"), ("100", "10cm")):
        assert r.data["p_impact_debris"][f"ge_{d}mm"] == pytest.approx(book[f"P_impact_debris_ge{key}_2yr"], rel=REL)
    # problem and text-support values (ch15_problems.out.json)
    f15 = r.data["by_thickness"]["1.5"]
    assert f15["faces"]["+X"]["debris"] == pytest.approx(problems["P15_3_ram_debris"], rel=REL)
    assert f15["N_debris"] / f15["N_total"] == pytest.approx(problems["T15_debris_share_1p5"], rel=1e-5)
    ram = (f15["faces"]["+X"]["debris"] + f15["faces"]["+X"]["met"]) / f15["N_total"]
    assert ram == pytest.approx(problems["T15_ram_share_1p5"], rel=1e-5)


def test_problem_15_4_ratios(problems):
    """P15.4: debris flux at the 1.5 mm perforation size and meteoroid G xi, 800 km over 505.8 km."""
    dc = ble.critical_diameter(ble.Wall.of("al6061-t6", 1.5e-3), 2800.0, 10e3)
    r = debris.nasa90_flux(dc, 800e3, I_D3, YEAR_D3, S_D3) / debris.nasa90_flux(dc, H_D3, I_D3, YEAR_D3, S_D3)
    assert r == pytest.approx(problems["P15_4_debris_ratio_800_over_506"], rel=1e-12)
    m = (meteoroid.focusing_factor(800e3) * meteoroid.shielding_mean(800e3)
         / (meteoroid.focusing_factor(H_D3) * meteoroid.shielding_mean(H_D3)))
    assert m == pytest.approx(problems["P15_4_met_ratio_800_over_506"], rel=1e-5)


def test_flux_and_ble_examples(book):
    f = run_case(EXAMPLES / "eosat1_flux_d3.yaml")
    assert f.passed
    assert f.data["particle_in_box"]["ratio"] == pytest.approx(book["pib_over_nasa90"], rel=1e-9)
    assert f.data["meteoroid_factors"]["G"] == pytest.approx(book["G_focus"], rel=REL)
    b = run_case(EXAMPLES / "eosat1_ble_d3.yaml")
    for t, v in book["by_thickness"].items():
        assert b.data["critical_diameter_mm"][t]["debris/perforation"] == pytest.approx(v["dcrit_debris_normal_mm"])
