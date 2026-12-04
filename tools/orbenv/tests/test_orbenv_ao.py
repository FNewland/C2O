import math

import numpy as np
import pytest

from orbenv_testutil import TRACK_FILE, book_json
from c2o_orbenv import ao, msis, orbit_ao, solar
from c2o_orbenv.atmosphere import M_O, cira72_density

V, T = 7685.0, 1022.0


@pytest.mark.parametrize("cos", [1.0, 0.5, 0.0, -0.3])
def test_flux_monte_carlo(cos):
    """Second route: Monte Carlo of the Maxwellian in the plate frame (D3 N10-23..25)."""
    an = ao.flux(1.0, V, T, cos)
    mc = ao.mc_flux(1.0, V, T, cos)
    assert mc == pytest.approx(an, rel=3e-3 if cos > -0.1 else 2e-2)


def test_flux_limits():
    # hyperthermal: cold beam
    assert ao.flux(1e13, 1e6, 1.0, 0.7) == pytest.approx(ao.flux_cold_beam(1e13, 1e6, 0.7), rel=1e-6)
    assert ao.flux(1e13, 1e6, 1.0, -0.7) == pytest.approx(0.0, abs=1e-6)
    # stationary gas: n <c> / 4 on any face
    for c in (1.0, 0.0, -1.0):
        assert ao.flux(1e13, 0.0, T, c) == pytest.approx(1e13 * ao.mean_speed(T) / 4, rel=1e-12)
    # side face: n c / (2 sqrt(pi))
    assert ao.flux(1.0, V, T, 0.0) == pytest.approx(ao.most_probable_speed(T) / (2 * math.sqrt(math.pi)), rel=1e-12)
    # tumbling one-sided plate in a cold beam: n V / 4
    assert ao.tumbling_flux(1.0, 1e6, 1.0) == pytest.approx(1e6 / 4, rel=1e-4)
    # flux is monotonic in cos
    g = ao.flux(1.0, V, T, np.linspace(-1, 1, 41))
    assert np.all(np.diff(g) > 0)


def test_d3_side_limit():
    """D3 N10-23: analytic side flux over n V = 0.03782 for s = 7.458 (T 1022 K, 7685 m/s)."""
    assert ao.flux_ratio(7685.27, 1021.52, 0.0) == pytest.approx(0.03782, abs=2e-5)


def test_erosion_definitions():
    ey = ao.erosion_yield("Kapton H", "misse2")
    assert ey == pytest.approx(3.0e-30)                      # 3.0e-24 cm^3 = 3.0e-30 m^3
    F = 8.43e21 * 1e4                                        # MISSE 2 fluence, m^-2
    d = ao.erosion_depth(ey, F)
    assert d == pytest.approx(252.9e-6, rel=1e-3)              # 0.253 mm over 3.95 yr on the ISS
    assert ao.fluence_from_witness(d, ey) == pytest.approx(F)
    rho = ao.yield_entry("Kapton H", "misse2")["density_g_cm3"] * 1e3
    dm = d * 1e-4 * rho                                      # 1 cm^2 sample
    assert ao.erosion_yield_from_mass_loss(dm, 1e-4, rho, F) == pytest.approx(ey)
    assert ao.time_to_erode(25e-6, ey, 1.227e13 * 1e4) / 86400 == pytest.approx(786.0, rel=1e-3)


def test_yield_sets_disagree_on_fep():
    """Finding: D3's FEP yield (BANKS2004, 0.037) is 5.4 x below the MISSE 2 value (0.200)."""
    r = ao.erosion_yield("FEP Teflon", "misse2") / ao.erosion_yield("FEP Teflon", "banks2004")
    assert r == pytest.approx(5.405, rel=1e-3)


def test_track_matches_book(repo, eosat1_track):
    """The tool's SGP4 track reproduces D3's (mean geodetic height 505.8 km, v_rel 7685 m/s)."""
    assert eosat1_track.mean_altitude_m() / 1e3 == pytest.approx(505.76, abs=0.01)
    j = book_json(repo, "ch13_mtq_authority.out.json")
    assert eosat1_track.vrel_mag.mean() == pytest.approx(j["v_rel_mean_m_s"], rel=1e-9)
    d = orbit_ao.read_track_file(TRACK_FILE)
    assert np.abs(d["cols"]["h_km"] * 1e3 - eosat1_track.h_m).max() < 1.0


def test_face_fluxes_equal_book_json(repo, eosat1_track):
    """Every face flux of D3 ch10_ao_fluence.out.json from the shipped track file (1e-5)."""
    j = book_json(repo, "ch10_ao_fluence.out.json")["10b_face_flux"]
    cos = orbit_ao.face_cosines(eosat1_track)
    for f in (70, 140, 200):
        a = orbit_ao.track_atmosphere(eosat1_track, f, "file", TRACK_FILE)
        fl = orbit_ao.face_fluxes(eosat1_track, a, cos)
        assert a.n_o.mean() == pytest.approx(j[f"F{f}"]["nO_mean_m3"], rel=1e-6)
        for k in orbit_ao.DEFAULT_FACES:
            if k.startswith("-X"):
                continue    # 1e-11 of ram: dominated by rounding
            assert fl[k].mean() * 1e-4 == pytest.approx(j[f"F{f}"][f"{k}_flux_cm2_s"], rel=1e-6), k
        # wings: the tool uses c2o_core's Sun vector (USNO formula), D3 its own low-precision one
        for k in ("wing front", "wing back"):
            assert fl[k].mean() * 1e-4 == pytest.approx(j[f"F{f}"][f"{k}_flux_cm2_s"], rel=2e-5), k
        assert fl["cold beam ram"].mean() * 1e-4 == pytest.approx(j[f"F{f}"]["cold_beam_ram_flux_cm2_s"], rel=1e-6)


def test_fluence_hand(eosat1_track):
    """Second route: ram fluence ~ mean(n_O) x mean(V) x t (cold beam, uncorrelated means)."""
    a = orbit_ao.track_atmosphere(eosat1_track, 140, "file", TRACK_FILE)
    cos = orbit_ao.face_cosines(eosat1_track, wings=False)
    ram = orbit_ao.face_fluxes(eosat1_track, a, cos)["+X (ram)"].mean()
    hand = a.n_o.mean() * eosat1_track.vrel_mag.mean()
    assert ram / hand == pytest.approx(1.0, abs=0.003)


def test_cira_route(eosat1_track):
    """D3 H4 / N10-38b: CIRA-72 mean at 513 km x 0.9 / m_O x V over the F140 ram flux = 1.206."""
    a = orbit_ao.track_atmosphere(eosat1_track, 140, "file", TRACK_FILE)
    cos = orbit_ao.face_cosines(eosat1_track, wings=False)
    ram = orbit_ao.face_fluxes(eosat1_track, a, cos)["+X (ram)"].mean()
    n_o = 0.9 * cira72_density(513e3) / M_O
    assert n_o * eosat1_track.vrel_mag.mean() / ram == pytest.approx(1.206, abs=1e-3)


def test_table_density_overestimates_track(eosat1_track):
    """The global-mean table at the track height gives 1.32-1.40 x the NRLMSIS track ram flux for EOSAT-1."""
    cos = orbit_ao.face_cosines(eosat1_track, wings=False)
    for f, lo, hi in ((70, 1.30, 1.34), (140, 1.31, 1.35), (200, 1.38, 1.42)):
        fl_file = orbit_ao.face_fluxes(eosat1_track, orbit_ao.track_atmosphere(eosat1_track, f, "file", TRACK_FILE), cos)
        fl_tab = orbit_ao.face_fluxes(eosat1_track, orbit_ao.track_atmosphere(eosat1_track, f, "table"), cos)
        r = fl_tab["+X (ram)"].mean() / fl_file["+X (ram)"].mean()
        assert lo < r < hi, (f, r)


def test_track_file_mismatch_refused(eosat1_track):
    from c2o_orbenv.track import Track
    short = Track(eosat1_track.t[:10], eosat1_track.lat_deg[:10], eosat1_track.lon_deg[:10],
                  eosat1_track.h_m[:10], eosat1_track.r_m[:10], eosat1_track.v_m_s[:10],
                  eosat1_track.vrel_m_s[:10], 30.0)
    with pytest.raises(ValueError):
        orbit_ao.atmosphere_file(short, 140, TRACK_FILE)
    with pytest.raises(KeyError):
        orbit_ao.atmosphere_file(eosat1_track, 100, TRACK_FILE)


@pytest.mark.skipif(not msis.available(), reason="pymsis not installed")
def test_track_file_regenerates(eosat1_track):
    a = orbit_ao.track_atmosphere(eosat1_track, 140, "pymsis")
    b = orbit_ao.track_atmosphere(eosat1_track, 140, "file", TRACK_FILE)
    assert np.allclose(a.n_o, b.n_o, rtol=1e-6) and np.allclose(a.T, b.T, rtol=1e-6)


@pytest.mark.skipif(not msis.available(), reason="pymsis not installed")
def test_forecast_pymsis(repo, eosat1_track):
    """D3 N10-33/35/36: month-by-month forecast with seasonal date shift reproduces the book exactly."""
    j = book_json(repo, "ch10_ao_fluence.out.json")["10c_fluence_forecast"]
    for w in ("predicted_f10.7", "high75_f10.7", "low75_f10.7"):
        months = solar.series_months(solar.swpc_series(w), "2026-08", 24)
        r = orbit_ao.monthly_forecast_fluence(eosat1_track, months, 2 * 365.25 * 86400, "pymsis")
        assert r["fluence_m2"] * 1e-4 == pytest.approx(j[w]["fluence_2yr_ram_cm2"], rel=1e-6)
        assert r["mean_f107"] == pytest.approx(j[w]["mean_f107"], rel=1e-9)


@pytest.mark.skipif(not msis.available(), reason="pymsis not installed")
def test_constant_activity_season_effect(eosat1_track):
    """Finding: D3's constant-F10.7 fluences sample the epoch day (20 Aug) only; spread over the
    24 calendar months (as D3's own forecast does) the F140 ram fluence is about 1.32 x higher."""
    months = [(t, 140.0) for t in solar.months("2026-08", 24)]
    r = orbit_ao.monthly_forecast_fluence(eosat1_track, months, 2 * 365.25 * 86400, "pymsis")
    assert r["fluence_m2"] * 1e-4 / 7.745e20 == pytest.approx(1.317, abs=0.01)
