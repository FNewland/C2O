"""Statistical margin and contacts / data volume."""
import math

import numpy as np
import pytest

from c2o_sclink import budget as B
from c2o_sclink import contacts as C
from c2o_sclink import eosat1io as E
from c2o_sclink import stats as S


def test_moments_closed_form_against_sampling():
    rng = np.random.default_rng(3)
    for d in S.DISTRIBUTIONS:
        t = S.Tolerance("x", 0.8, -1.4, d)
        mu, var = t.moments()
        s = t.sample(2_000_000, rng)
        assert s.mean() == pytest.approx(mu, abs=3e-3) and s.var() == pytest.approx(var, rel=5e-3)
    with pytest.raises(ValueError):
        S.Tolerance("bad", -0.1, -1.0)


def test_s8_table_3_4_statistics(s8):
    book = s8("ch03_margin_statistics")
    tol = [S.Tolerance(n, f, a, d) for n, f, a, d in book.TOL_DL]
    r = S.analyse(25.973295663109205, tol, 2.0, 1_000_000, 1)
    ref, _ = book.analyse(25.973295663109205, book.TOL_DL, 2)
    for k in ("mean_db", "sigma_db", "worst_case_db", "rss_adverse_db", "mean_minus_2sigma_db",
              "mc_p2p275pct_db", "mc_p0p135pct_db", "mc_min_db"):
        assert r[k] == pytest.approx(ref[k], abs=1e-9), k
    assert r["mean_minus_2sigma_db"] == pytest.approx(23.18, abs=0.005)
    assert r["mc_mean_db"] == pytest.approx(r["mean_db"], abs=0.01)    # MC route = analytic route
    assert r["mc_sigma_db"] == pytest.approx(r["sigma_db"], abs=0.01)


@pytest.fixture(scope="module")
def run48(cfg):
    o = cfg.orbit
    ts, r, v = C.propagate_ecef(o.tle1, o.tle2, o.epoch, 48 * 3600.0, 2.0)
    return cfg, ts, r, v


def test_passes_match_s8_chapter_2(run48):
    cfg, ts, r, v = run48
    passes = []
    rdot_max = 0.0
    for st in E.stations(cfg):
        el, rng, rdot = C.look_angles(r, v, st)
        ps = C.find_passes(ts, el, st)
        passes += [(p, rng[p.i0:p.i1], rdot[p.i0:p.i1]) for p in ps if p.complete]
    assert len(passes) == 103                                          # S8 WE 2.2
    hi = max(passes, key=lambda x: x[0].max_elevation_deg)
    assert hi[0].station == "Svalbard" and hi[0].max_elevation_deg == pytest.approx(85.55, abs=0.01)
    assert hi[0].duration_s == 548.0 and hi[1].min() / 1e3 == pytest.approx(507.1, abs=0.1)
    assert np.max(np.abs(hi[2])) == pytest.approx(7087, abs=1)
    ten = min(passes, key=lambda x: abs(x[0].max_elevation_deg - 10))
    assert ten[0].station == "Inuvik" and ten[0].duration_s == 326.0
    # route 2 bound: range rate below the circular speed; overhead pass duration (non-rotating Earth)
    v_circ = math.sqrt(3.986004418e14 / (6371e3 + 513e3))
    assert max(np.max(np.abs(x[2])) for x in passes) < v_circ
    assert B.overhead_pass_duration(math.radians(5), 513e3, 6371e3) == pytest.approx(562, abs=1)
    assert hi[0].duration_s < B.overhead_pass_duration(math.radians(5), 513e3, 6371e3)


def test_data_volume_accounting(cfg):
    gts = E.station_gt(cfg)
    tiers = E.tiers(cfg)
    o = cfg.orbit
    sts = E.stations(cfg)
    link_for = lambda s: E.downlink(cfg, gts[s])
    r = C.data_volume(o.tle1, o.tle2, o.epoch, 86400.0, 2.0, sts, link_for, tiers, 3.0)
    fixed = C.data_volume(o.tle1, o.tle2, o.epoch, 86400.0, 2.0, sts, link_for, tiers, 3.0, fixed_tier="LOW")
    # every pass closes LOW with > 3 dB, so the fixed-LOW volume is rate x contact time per station
    for s, v in fixed["per_station"].items():
        assert v["volume_bits"] == pytest.approx(16000 * v["contact_s"], rel=1e-12)
    # the adaptive ladder moves more than LOW alone and no more than HIGH all the time
    for s, v in r["per_station"].items():
        assert fixed["per_station"][s]["volume_bits"] <= v["volume_bits"] <= 128000 * v["contact_s"]
    tot = sum(p.volume_bits for p in r["passes"])
    assert tot <= sum(v["volume_bits"] for v in r["per_station"].values()) + 1e-6
    assert r["volume_bits_per_day_best_station"] <= sum(v["volume_bits"] for v in r["per_station"].values())
    # HIGH is never used below its 10 deg ground-policy elevation
    t = {x.name: x for x in tiers}
    rate, idx = C.rung_rates(link_for("Troll"), tiers, np.radians([5, 9.9, 10.0, 60]), 3.0)
    assert list(rate) == [16000, 16000, 128000, 128000]
    assert t["HIGH"].min_elevation_rad == pytest.approx(math.radians(10))
