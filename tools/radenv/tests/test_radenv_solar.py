"""ESP model, years of high activity, Stormer cutoff and transmission."""
import numpy as np
import pytest

from radenv_testutil import book_json
from c2o_radenv import solar


def test_table_i4_all_entries():
    for r in solar.table_i4_check():
        assert abs(r["error_pct"]) < 0.3, r


def test_median_is_lognormal_median():
    # cl = 0.5 -> exp(mu) = T mean / sqrt(1 + RV/T)
    T = 2.0
    mean, rv = 9.089e9, 11.239
    assert solar.esp_fluence(10, T, 0.5) == pytest.approx(T * mean / np.sqrt(1 + rv / T), rel=1e-12)


def test_active_years():
    assert solar.cycle_max_year(25) == 2024.5
    assert solar.active_years(2026.64, 2029.64) == pytest.approx(2.36)
    assert solar.active_years(2026.64, 2028.64) == pytest.approx(2.0)
    assert solar.active_years(2030.0, 2032.0) == 0.0
    assert solar.esp_fluence(10, 0.0, 0.95) == 0.0


def test_cutoff_and_rigidity():
    assert solar.stormer_cutoff_gv(4.0) == pytest.approx(1.0)
    assert float(solar.proton_rigidity_gv(10.0)) == pytest.approx(0.137, abs=5e-4)
    assert float(solar.proton_rigidity_gv(100.0)) == pytest.approx(0.445, abs=5e-4)
    assert solar.stormer_cutoff_gv(np.inf) == 0.0 and solar.stormer_cutoff_gv(999.0) == 0.0
    # storm: dPc/Pc = 0.54 exp(-Pc/2.9) at 1 GV -> 0.38 (D3 ch. 4)
    assert 1 - solar.stormer_cutoff_gv(4.0, storm=True) == pytest.approx(0.54 * np.exp(-1 / 2.9))


def test_transmission_limits():
    assert solar.transmission([1.0, 10.0], np.full(10, np.inf)).tolist() == [1.0, 1.0]
    assert solar.transmission([10.0, 1000.0], np.ones(10)).tolist() == [0.0, 0.0]   # Pc = 16 GV
    assert solar.transmission([2e4], np.ones(10)).tolist() == [1.0]


def test_transmission_equals_d3(d3):
    d = book_json(d3, "data/ch06_spectra.json")
    L = solar.eosat1_L()
    t = solar.transmission(d["Esep"], L)
    assert t == pytest.approx(np.array(d["sep_trans"]), abs=2e-4)     # one sample in 10 080
    ts = solar.transmission(d["Esep"], L, storm=True)
    assert ts == pytest.approx(np.array(d["sep_trans_storm"]), abs=2e-4)
    assert float(np.mean(L > 5)) == pytest.approx(d["frac_time_L_gt_5"], abs=2e-4)
    # the book's rounded L reproduces its own transmission exactly (same function)
    Lb = np.array(d["L_all"])
    assert solar.transmission(d["Esep"], Lb) == pytest.approx(np.array(d["sep_trans"]), abs=1e-12)


def test_esp_matches_d3(d3):
    d = book_json(d3, "data/ch06_spectra.json")
    for cl in ("0.9", "0.95"):
        for dur, ay in (("3yr", d["active_years_3yr"]), ("2yr", d["active_years_2yr"])):
            got = [solar.esp_fluence(E, ay, float(cl)) for E in d["Esep"]]
            assert got == pytest.approx(d["esp"][cl][dur], rel=1e-12)


def test_unknown_energy_refused():
    with pytest.raises(ValueError):
        solar.esp_fluence(12.0, 2.0, 0.95)
    with pytest.raises(ValueError):
        solar.esp_fluence(10.0, 2.0, 1.2)
