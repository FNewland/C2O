"""Scalar entry points for the benchmark files (``method:`` in ``benchmarks/*.yaml``).

Each takes SI keyword inputs (``c2o_core.bench`` parses the unit strings) and
returns one float. They call the tool's public functions; nothing is
recomputed here.
"""
from __future__ import annotations

import math
from datetime import timezone

import numpy as np

from . import antenna as A
from . import budget as B
from . import modcod as M
from . import noise as N
from . import stats as S


def slant_range(el, alt, r_earth) -> float:
    return float(B.slant_range(el, alt, r_earth))


def fspl(d, f) -> float:
    return float(B.fspl_db(d, f))


def atm_cosec(el, zenith_db, ref_el) -> float:
    return float(B.Atmosphere("cosec", zenith_db, ref_el).loss_db(el, 2.2e9))


def margin(el, freq, tx_power_dbw, tx_gain_dbi, g_t_dbk, alt, r_earth, atm_zenith_db, pol_db, impl_db,
           rate, coding_gain_db, required_ebn0_db=9.6, derate_10_db=0.0, derate_30_db=0.0, rx_gain_dbi=None,
           tsys=None) -> float:
    rx = B.Receiver(g_t_dbk=g_t_dbk) if rx_gain_dbi is None else B.Receiver(gain_dbi=rx_gain_dbi, tsys_k=tsys)
    link = B.Link("bench", freq, tx_power_dbw, tx_gain_dbi, rx, alt, r_earth,
                  atmosphere=B.Atmosphere("cosec", atm_zenith_db, math.radians(30)), pol_loss_db=pol_db,
                  impl_loss_db=impl_db,
                  gt_derate=B.GtDerate(((math.radians(10), derate_10_db), (math.radians(30), derate_30_db))),
                  required_ebn0_db=required_ebn0_db)
    return float(B.margin_db(link, el, B.Tier("t", rate, coding_gain_db)))


def eosat1_margin(el, station, tier, earth_radius=None, preset="downlink") -> float:
    """Margin straight from sim/configs/eosat1 through the tool's EOSAT-1 reader."""
    from . import eosat1io as E
    cfg = E.load()
    if preset == "beacon":
        link, t = E.beacon(cfg)
    else:
        link = E.downlink(cfg, E.station_gt(cfg)[station])
        t = {x.name: x for x in E.tiers(cfg)}[tier]
    if earth_radius:
        link = link.with_(r_earth_m=earth_radius)
    return float(B.margin_db(link, el, t))


def ber_bpsk(ebn0_db) -> float:
    return M.ber_bpsk(ebn0_db) * 1e6


def coding_gain(code) -> float:
    return M.coding_gain_db(code)[0]


def occupied_bw(rate, modulation, coding, alpha) -> float:
    sch = M.coding_scheme(coding)
    return M.occupied_bandwidth_hz(M.channel_symbol_rate(rate, modulation, sch["rs"], (1115, 1107),
                                                         sch["conv_rate"]), alpha)


def nf_temp(nf_db) -> float:
    return N.nf_to_temp(nf_db)


def sensitivity(t_ant, feed_loss_db, nf_db, rate, ebn0_db) -> float:
    return N.sensitivity_dbm(N.tsys(t_ant, feed_loss_db, nf_db, "input"), rate, ebn0_db)


def antenna_temperature(boresight_dbi, floor_dbi, alt, r_earth, t_earth, t_sky) -> float:
    q = A.cosq_q(boresight_dbi)
    return N.antenna_temperature(lambda th: A.cosq(th, q, floor_dbi), alt, r_earth, "nadir", t_earth, t_sky)["t_ant_k"]


def dipole_directivity(l_over_lambda) -> float:
    return A.directivity(lambda th: A.dipole(th, l_over_lambda))


def short_dipole_directivity() -> float:
    return A.directivity(A.short_dipole)


def dipole_resistance(l_over_lambda) -> float:
    return A.dipole_radiation_resistance(l_over_lambda)


def cosq_directivity_dbi(q) -> float:
    return 10 * math.log10(A.directivity(lambda th: A.cosq(th, q)))


def cosq_angle(boresight_dbi, gain_dbi) -> float:
    return A.cosq_angle_for_gain(gain_dbi, A.cosq_q(boresight_dbi))


def patch_width(f, eps_r, h) -> float:
    return A.patch_design(f, eps_r, h).width_m


def patch_length(f, eps_r, h) -> float:
    return A.patch_design(f, eps_r, h).length_m


def patch_directivity_dbi(f, eps_r, h, side) -> float:
    return A.patch_summary(side, side, eps_r, h, f)["directivity_dbi"]


def pointing(offset, hpbw) -> float:
    return float(A.pointing_loss_db(offset, hpbw))


def polloss(ar1_db, ar2_db, same_sense=True, dtau=0.0) -> float:
    return A.polarisation_loss_db(float(ar1_db), float(ar2_db), bool(same_sense), dtau)


def mismatch(vswr) -> float:
    return A.mismatch_loss_db(vswr)


def sphere_fraction_below(boresight_dbi, floor_dbi, threshold_dbi) -> float:
    g = A.gain_of_kind("cosq", boresight_dbi=boresight_dbi, floor_dbi=floor_dbi)
    ants = [A.BodyAntenna("z", (0, 0, 1), g), A.BodyAntenna("n", (0, 0, -1), g)]

    def gfun(th):
        return A.combined_gain_dbi(ants, np.stack([np.sin(th), 0 * th, np.cos(th)], axis=-1), "switch")
    return A.sphere_statistics(gfun, [threshold_dbi])["fraction_below"][float(threshold_dbi)]


S8_TOL_DL = [("PA output power", 0.5, -1.0, "uniform"), ("Feed and implementation", 0.3, -0.5, "triangular"),
             ("Spacecraft antenna gain", 1.0, -1.5, "uniform"), ("Atmosphere and polarisation", 0.3, -0.5, "triangular"),
             ("Ground station G/T", 0.75, -0.75, "gaussian"), ("Ground pointing", 0.0, -0.3, "uniform"),
             ("Demodulator implementation", 0.3, -0.7, "triangular")]


def stats_mean_minus_2sigma(design_db) -> float:
    tol = [S.Tolerance(*x) for x in S8_TOL_DL]
    return S.analyse(design_db, tol, 2.0, samples=0)["mean_minus_2sigma_db"]


def passes_48h() -> float:
    from . import contacts as C
    from . import eosat1io as E
    cfg = E.load()
    o = cfg.orbit
    ts, r, v = C.propagate_ecef(o.tle1, o.tle2, o.epoch.astimezone(timezone.utc), 48 * 3600.0, 2.0)
    n = 0
    for st in E.stations(cfg):
        el, _, _ = C.look_angles(r, v, st)
        n += sum(p.complete for p in C.find_passes(ts, el, st))
    return float(n)


def pass_volume_after_realtime(rate, duration, realtime_rate) -> float:
    """Playback volume of one pass at ``rate`` after real-time housekeeping takes ``realtime_rate`` (bits)."""
    return (rate - realtime_rate) * duration
