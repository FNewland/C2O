"""S1 WE 10.1 benchmark models: plate and cantilever, against the closed forms (via T3) and the book."""
import math

import pytest

from fe_bridge_testutil import book_json
from c2o_fe_bridge import closed_form as cf
from c2o_fe_bridge import models
from c2o_fe_bridge.report import compare, reference_rows, we101_values


@pytest.fixture(scope="module")
def we101(fe, tmp_path_factory):
    return we101_values(tmp_path_factory.mktemp("we101"))


def test_we101_reproduces_s1_numbers(we101):
    rows = [r for r in compare(reference_rows(), we101) if r["run"] == "we101"]
    assert len(rows) == 23
    bad = [(r["id"], r["key"], r["computed"], r["value"]) for r in rows if not r["agrees"]]
    assert not bad


def test_we101_matches_cached_book_run(we101):
    """Same solver, same mesh: the tool and S1's ch10_fe_benchmarks.py agree to the printed digit of ccx."""
    b = book_json("ch10_fe_benchmarks")
    if b is None:
        pytest.skip("S1 cached outputs not present")
    for row in b["plate"]:
        assert we101[f"plate_{row['element']}_{row['n_short']}"] == pytest.approx(row["f1_Hz"], rel=1e-6)
        assert we101[f"plate_{row['element']}_{row['n_short']}_f2"] == pytest.approx(row["f2_Hz"], rel=1e-6)
    for c in b["cantilever"]:
        k = c["kind"]
        assert we101[f"cant_{k}_defl_mm"] == pytest.approx(c["tip_defl_m"] * 1e3, rel=1e-6)
        assert we101[f"cant_{k}_f1"] == pytest.approx(c["f"][0], rel=1e-6)
        assert we101[f"cant_{k}_f2"] == pytest.approx(c["f_bend2_Hz"], rel=1e-6)


def test_plate_closed_form_two_routes():
    """Navier (T3 closed form) against the T3 finite-difference route."""
    from c2o_struct.plate import fd_study, rigidity
    a, b, h, rho_h = 0.209, 0.342, 1.6e-3, 0.535 / (0.209 * 0.342)
    f = cf.ssss_plate(a, b, 20e9, h, 0.13, rho_h)
    assert f == pytest.approx(fd_study(a, b, rigidity(20e9, h, 0.13), rho_h)["richardson"], rel=1e-4)
    D = 20e9 * h ** 3 / (12 * (1 - 0.13 ** 2))
    assert f == pytest.approx(math.pi / 2 * (1 / a ** 2 + 1 / b ** 2) * math.sqrt(D / rho_h), rel=1e-12)


def test_cccc_plate_against_fd(fe, tmp_path):
    a, b, t, E, nu, rho = 0.2, 0.3, 2e-3, 68.9e9, 0.33, 2700.0
    r = models.plate(a, b, t, E, nu, rho, 24, "S8R", "CCCC", 2, tmp_path)
    ref = models.plate_reference(a, b, t, E, nu, rho, "CCCC")
    assert r["f_Hz"][0] == pytest.approx(ref["f1_Hz"], rel=0.012)      # S1 N6.60: 332.0 Hz


def test_cantilever_three_elements(fe, tmp_path):
    out = {k: models.cantilever(k, 0.366, 0.010, 0.002, 71.7e9, 0.33, 2810.0, n, 1.0, 4, tmp_path)
           for k, n in (("B32", 10), ("S8R", 20), ("C3D20R", 20))}
    ref = out["S8R"]["closed"]
    assert ref["tip_defl_m"] == pytest.approx(1.0 * 0.366 ** 3 / (3 * 71.7e9 * 0.010 * 0.002 ** 3 / 12))
    assert abs(out["C3D20R"]["err_f1_pct"]) < 1.0 and abs(out["C3D20R"]["err_defl_pct"]) < 1.0
    f1 = [o["f_Hz"][0] for o in out.values()]
    assert max(f1) / min(f1) < 1.035
    s8 = out["S8R"]
    assert s8["root_sxx_max_Pa"] == pytest.approx(s8["root_sxx_closed_Pa"], rel=0.03)
    assert out["B32"]["f_stiff1_Hz"] == pytest.approx(ref["f1_stiff_Hz"], rel=0.01)   # F10.13


def test_ccx_manual_bar(fe, tmp_path):
    r = models.bar_modes(1.0, 1.5, 8.0, 210000.0, 0.3, 7.8e-9, (2, 2, 16), 4, tmp_path)
    assert r["f_Hz"][0] == pytest.approx(13096, rel=0.005)
    assert r["f_Hz"][1] / r["f_Hz"][0] == pytest.approx(19320 / 13096, rel=0.001)
    bk = models.bar_buckling(1.0, 1.5, 8.0, 210000.0, 0.3, 1.0, (2, 2, 16), tmp_path)
    assert bk["P_cr"] == pytest.approx(1011.3, rel=0.005)
    assert bk["P_cr"] == pytest.approx(math.pi ** 2 * 210000 * 1.5 / 12 / (2 * 8.0) ** 2, rel=0.005)
