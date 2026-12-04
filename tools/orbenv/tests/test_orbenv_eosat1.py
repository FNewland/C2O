"""EOSAT-1 example cases reproduce the numbers of books/D3 (VALIDATION.md section 3)."""
import pytest

from orbenv_testutil import EXAMPLES, book_json
from c2o_orbenv import validation
from c2o_orbenv.cases import run_case


@pytest.fixture(scope="module")
def rows(repo):
    return validation.d3_rows()


def test_every_d3_number_reproduced(rows):
    bad = [r for r in rows if not r["passed"]]
    assert not bad, bad
    assert len(rows) >= 60


def test_lifetimes_match_book_json(repo):
    """Full-precision comparison with ch14_lifetime.out.json (not the rounded NUMBERS values)."""
    j = book_json(repo, "ch14_lifetime.out.json")
    d = validation.example_results()["lifetime"]
    m = {"513": 513, "505p8": 505.8}
    for f in (70, 140, 200):
        for lab, h in m.items():
            got = d["lifetimes"][f"F{f}|h{h:g}|B77.9"]["lifetime_yr"]
            assert got == pytest.approx(j[f"life_F{f}_h{lab}_B77p9"], rel=1e-9)
        assert d["lifetimes"][f"F{f}|h505.8|B21"]["lifetime_yr"] == pytest.approx(j[f"life_F{f}_h505p8_B21"], rel=1e-9)
    for lab in ("pred", "high75", "low75", "pred_weak26"):
        for l2, h in m.items():
            got = d["lifetimes"][f"{lab}|h{h:g}|B77.9"]["lifetime_yr"]
            assert got == pytest.approx(j[f"life_fc_{lab}_h{l2}_B77p9"], rel=1e-9)
        assert d["lifetimes"][f"{lab}|h505.8|B21"]["lifetime_yr"] == pytest.approx(j[f"life_fc_{lab}_h505p8_B21"], rel=1e-9)
    assert d["closed_form"]["tau_yr"] == pytest.approx(j["closed_form_F140_yr"], rel=1e-9)
    for k, key in (("5", "h_for_5yr_F70"), ("25", "h_for_25yr_F70")):
        t = [x for x in d["targets"] if x["lifetime_yr"] == float(k) and x["scenario"] == "F70"][0]
        assert t["h_km"] == pytest.approx(j[key], abs=1e-6)
    for f in (70, 140, 200):
        mk = d["makeup"][f"F{f}|B77.9"]
        assert mk["rho_track"] == pytest.approx(j[f"rho_track_F{f}"], rel=1e-6)
        assert mk["dv_m_s_yr"] == pytest.approx(j[f"dv_per_yr_F{f}_B77p9"], rel=1e-6)
        assert mk["decay_km_yr"] == pytest.approx(j[f"dadt_F{f}_km_per_yr"], rel=1e-6)


def test_ao_matches_book_json(repo):
    j = book_json(repo, "ch10_ao_fluence.out.json")
    d = validation.example_results()["ao"]
    for f in (70, 140, 200):
        for face, v in j["10c_fluence_constant"][f"F{f}"].items():
            if face.startswith("-X"):
                continue
            tol = 2e-5 if face.startswith("wing") else 1e-6
            assert d["constant"][f"F{f}"]["fluence_cm2"][face] == pytest.approx(v, rel=tol), face
        for mat in ("Kapton H", "polyethylene", "Mylar D", "FEP Teflon"):
            assert d["constant"][f"F{f}"]["erosion_um"][mat]["+X (ram)"] == pytest.approx(
                j["10d_erosion_um"][f"F{f}"][mat]["+X (ram)"], rel=1e-6)
        assert d["constant"][f"F{f}"]["days_to_erode"]["Kapton H"] == pytest.approx(
            j["10d_time_to_erode_25um_kapton_days"][f"F{f}"], rel=1e-6)
    assert d["cira_check"]["ratio_to_model"] == pytest.approx(j["10e_check_cira"]["ratio_to_msis_F140_ram"], rel=1e-6)


def test_density_case_passes(repo):
    res = run_case(EXAMPLES / "eosat1_density.yaml")
    assert res.passed and len(res.checks) == 3
    # the global mean is not the orbit mean: LTAN-10 track over the epoch day is 0.73-0.77 x
    for f in (70, 140, 200):
        assert 0.70 < res.data["track"][f"F{f}"]["ratio"] < 0.80


def test_spacecdf_comparison_recorded(repo):
    d = validation.example_results()["lifetime"]
    sc = d["spacecdf"]
    if isinstance(sc, str):
        pytest.skip(sc)
    # SpaceCDF (Ap 12, Hathaway Cycle 26, R = WGS-84 + h, 150 km stop) vs D3's forecast: same order
    assert 0.8 < sc["lifetimes_yr"]["nominal|h513"] / d["lifetimes"]["pred|h513|B77.9"]["lifetime_yr"] < 1.1
