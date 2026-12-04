"""Range-energy tables, LET, dose of a fluence: NIST values and second routes."""
import numpy as np
import pytest

from c2o_radenv import data, runits, stopping


def test_shipped_tables_checksums():
    assert all(data.verify_all().values())


def test_table_values_and_inverse():
    pAl = stopping.table("pstar", "Al")
    assert float(pAl.range(100.0)) == pytest.approx(10.01, rel=1e-9)
    assert float(pAl.range(10.0)) == pytest.approx(0.1705, rel=1e-9)
    E = np.geomspace(0.5, 500, 40)
    assert pAl.energy(pAl.range(E)) == pytest.approx(E, rel=1e-9)
    eAl = stopping.table("estar", "Al")
    assert float(eAl.range(1.0)) == pytest.approx(0.5546, rel=1e-9)
    assert eAl.threshold(0.675) == pytest.approx(1.18, abs=0.005)          # D3 5-7


@pytest.mark.parametrize("mat", ["Al", "Si"])
def test_bethe_second_route(mat):
    """Bethe without shell/density corrections vs PSTAR electronic stopping: within 2 %
    from 10 to 300 MeV (D3 5-1..5-3: +1.6 % at 10 MeV, +0.2 % at 100 MeV)."""
    T = stopping.table("pstar", mat)
    for E in (10.0, 30.0, 100.0, 300.0):
        assert float(stopping.bethe_proton(E, mat)) == pytest.approx(float(T.stopping(E, "el")), rel=0.02)


def test_residual_two_routes():
    pAl = stopping.table("pstar", "Al")
    t = runits.areal_g_cm2("2.5 mm Al")
    assert t == pytest.approx(0.675)
    for E0 in (30.0, 50.0, 100.0):
        a = float(pAl.residual([E0], t)[0])
        b = stopping.integrate_stopping(E0, t)
        assert a == pytest.approx(b, rel=1e-3)
    assert float(pAl.residual([50.0], t)[0]) == pytest.approx(43.16, abs=0.01)   # D3 5-10
    assert float(pAl.residual([20.0], t)[0]) == 0.0
    assert stopping.integrate_stopping(20.0, t) == 0.0


def test_let_and_charge():
    assert float(stopping.let_si(50.0)) == pytest.approx(0.00985, abs=5e-6)      # D3 5-11
    assert float(stopping.let_to_charge_pc_per_um(1.0)) == pytest.approx(0.01037, abs=1e-5)  # 5-14
    assert stopping.mev_per_pc() == pytest.approx(22.47, abs=0.01)
    # LET -> charge -> energy closes: 1 pC/um of track in Si deposits mev_per_pc MeV per um
    q = float(stopping.let_to_charge_pc_per_um(40.0))
    assert q * stopping.mev_per_pc() == pytest.approx(40.0 * 1000 * stopping.RHO_SI * 1e-4, rel=1e-12)


def test_fluence_to_dose():
    S = float(stopping.table("pstar", "Si").stopping(50.0))
    d = float(stopping.fluence_to_dose_rad(1e10, S))
    assert d == pytest.approx(1e10 * S * 1.602176634e-13 * 1e3 * 100, rel=1e-12)   # J/g -> rad
    assert d == pytest.approx(1579, rel=1e-3)                                      # D3 5-16


def test_mu_en_si():
    assert stopping.mu_en_si(0.3) == pytest.approx(0.02932, rel=2e-3)


def test_units_boundary():
    assert runits.energy_mev("300 keV") == pytest.approx(0.3)
    assert runits.areal_g_cm2("6.75 kg/m2") == pytest.approx(0.675)
    assert runits.areal_g_cm2("100 um Pyrex") == pytest.approx(0.0223)
    assert runits.dose_rad("2.9 krad") == pytest.approx(2900)
    assert runits.dose_rad("29 Gy") == pytest.approx(2900)
    assert runits.years("365.25 d") == pytest.approx(1.0)
    for bad in (50, "50", "2.5 mm"):
        with pytest.raises(runits.RadUnitError):
            runits.energy_mev(bad) if bad != "2.5 mm" else runits.areal_g_cm2(bad)
