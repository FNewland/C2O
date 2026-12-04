"""EOSAT-1 link parameters read through ``c2o_core.eosat1`` (read-only, with provenance).

Files: ``subsystems/ttc.yaml`` (frequencies, PA levels, gains, losses, ladder,
UHF beacon), ``planning/ground_stations.yaml`` (station G/T), ``orbit.yaml``
(TLE, mean altitude, spherical Earth radius, canonical station geometry),
``geometry.yaml`` (antenna positions and boresights).

Two values S8 uses are not in the configuration: the ground EIRP of the
uplink (53 dBW) and the spacecraft system noise temperature (800 K), both from
``manual/05_ttc.md`` section 3.1. The uplink preset therefore needs them from
the case file.
"""
from __future__ import annotations

import math

from .budget import Atmosphere, GtDerate, Link, Receiver, Tier
from .contacts import GroundStation

TTC = "subsystems/ttc.yaml"
GS = "planning/ground_stations.yaml"


def load(root=None):
    from ._core import c2o_core  # noqa: F401
    from c2o_core import eosat1
    return eosat1.load(root, numbers=None)


def _v(cfg, key, sources, name=None):
    val = cfg.get(key)
    sources[name or key] = str(val.source)
    return val.v


def orbit(cfg, sources=None) -> tuple[float, float]:
    """(mean altitude m, spherical Earth radius m) from orbit.yaml."""
    s = {} if sources is None else sources
    return float(_v(cfg, "orbit.yaml:altitude_km", s, "alt_m")), float(_v(cfg, "orbit.yaml:earth_radius_km", s, "r_earth_m"))


def tiers(cfg, sources=None) -> list[Tier]:
    s = {} if sources is None else sources
    raw = cfg.raw(f"{TTC}:tm_rate_tiers")
    out = []
    for i, t in enumerate(raw):
        s[f"tier.{t['name']}"] = str(cfg.get(f"{TTC}:tm_rate_tiers[{i}].bps").source)
        out.append(Tier(t["name"], float(t["bps"]), float(t.get("coding_gain_db", 0.0)),
                        t.get("modulation", "BPSK"), t.get("coding", ""),
                        math.radians(float(t.get("min_elevation_deg", 0.0)))))
    return out


def station_gt(cfg, sources=None) -> dict[str, float]:
    s = {} if sources is None else sources
    raw = cfg.raw(f"{GS}:ground_stations")
    for i, st in enumerate(raw):
        s[f"g_t.{st['name']}"] = str(cfg.get(f"{GS}:ground_stations[{i}].g_t_db").source)
    return {st["name"]: float(st["g_t_db"]) for st in raw}


def stations(cfg) -> list[GroundStation]:
    """Canonical station geometry (orbit.yaml), defect #42 of the simulator."""
    return [GroundStation(s.name, s.lat_rad, s.lon_rad, s.alt_m, s.min_elevation_rad) for s in cfg.orbit.stations]


def _derate(cfg) -> GtDerate:
    return GtDerate(((math.radians(10.0), float(cfg.raw(f"{TTC}:gt_derate_below_10deg_db"))),
                     (math.radians(30.0), float(cfg.raw(f"{TTC}:gt_derate_below_30deg_db")))))


def downlink(cfg, g_t_dbk: float, tx_power_w: float | None = None, sources=None) -> Link:
    """S-band downlink as ttc.yaml defines it: power at the antenna port eirp_dbw at
    pa_ref_power_w, scaled by 10 log(P / P_ref); EIRP = that + sc_gain_dbi."""
    s = {} if sources is None else sources
    alt, re = orbit(cfg, s)
    p_ref = float(_v(cfg, f"{TTC}:pa_ref_power_w", s))
    p = p_ref if tx_power_w is None else tx_power_w
    return Link(
        name="S-band downlink", direction="downlink",
        freq_hz=float(_v(cfg, f"{TTC}:dl_freq_mhz", s)),
        tx_power_dbw=float(_v(cfg, f"{TTC}:eirp_dbw", s)) + 10 * math.log10(p / p_ref),
        tx_gain_dbi=float(_v(cfg, f"{TTC}:sc_gain_dbi", s)),
        rx=Receiver(g_t_dbk=g_t_dbk), alt_m=alt, r_earth_m=re,
        atmosphere=Atmosphere("cosec", float(_v(cfg, f"{TTC}:atmospheric_loss_db", s)), math.radians(30.0)),
        pol_loss_db=float(_v(cfg, f"{TTC}:polarization_loss_db", s)),
        impl_loss_db=float(_v(cfg, f"{TTC}:implementation_loss_db", s)),
        gt_derate=_derate(cfg), required_ebn0_db=float(_v(cfg, f"{TTC}:required_eb_n0_db", s)))


def beacon(cfg, sources=None) -> tuple[Link, Tier]:
    """UHF beacon (ttc.yaml beacon block); the S-band G/T de-rate is applied, as ttc_basic does."""
    s = {} if sources is None else sources
    alt, re = orbit(cfg, s)
    b = f"{TTC}:beacon."
    link = Link(
        name="UHF beacon", direction="downlink",
        freq_hz=float(_v(cfg, b + "dl_freq_mhz", s)),
        tx_power_dbw=10 * math.log10(float(_v(cfg, b + "rf_power_w", s))),
        tx_gain_dbi=float(_v(cfg, b + "sc_gain_dbi", s)),
        rx=Receiver(g_t_dbk=float(_v(cfg, b + "gs_g_t_db", s))), alt_m=alt, r_earth_m=re,
        atmosphere=Atmosphere("cosec", float(_v(cfg, b + "atmospheric_loss_db", s)), math.radians(30.0)),
        pol_loss_db=float(_v(cfg, b + "polarization_loss_db", s)),
        impl_loss_db=float(_v(cfg, b + "implementation_loss_db", s)),
        gt_derate=_derate(cfg), required_ebn0_db=float(_v(cfg, b + "required_eb_n0_db", s)))
    tier = Tier("BEACON", float(_v(cfg, b + "bps", s)), float(_v(cfg, b + "coding_gain_db", s)), "GMSK")
    return link, tier


def uplink(cfg, ground_eirp_dbw: float, tsys_k: float, sources=None) -> tuple[Link, Tier]:
    """S-band telecommand uplink: ground EIRP (case file), spacecraft G/T = sc_gain - 10 log T_sys.
    The losses and the requirement are ttc.yaml's; no G/T de-rate (that is a ground-antenna effect)."""
    s = {} if sources is None else sources
    alt, re = orbit(cfg, s)
    g = float(_v(cfg, f"{TTC}:sc_gain_dbi", s))
    link = Link(
        name="S-band uplink", direction="uplink",
        freq_hz=float(_v(cfg, f"{TTC}:ul_freq_mhz", s)),
        tx_power_dbw=ground_eirp_dbw, tx_gain_dbi=0.0,
        rx=Receiver(gain_dbi=g, tsys_k=tsys_k), alt_m=alt, r_earth_m=re,
        atmosphere=Atmosphere("cosec", float(_v(cfg, f"{TTC}:atmospheric_loss_db", s)), math.radians(30.0)),
        pol_loss_db=float(_v(cfg, f"{TTC}:polarization_loss_db", s)),
        impl_loss_db=float(_v(cfg, f"{TTC}:implementation_loss_db", s)),
        required_ebn0_db=float(_v(cfg, f"{TTC}:required_eb_n0_db", s)))
    tier = Tier("TC", float(_v(cfg, f"{TTC}:tc_uplink_rate_bps", s)), 0.0, "BPSK")
    return link, tier


def antennas(cfg) -> list[dict]:
    """geometry.yaml antennas (id, kind, position, boresight, length)."""
    return list(cfg.raw("geometry.yaml:antennas"))


def pa_levels_w(cfg) -> dict[str, float]:
    return {k: float(cfg.raw(f"{TTC}:pa_{k}_power_w")) for k in ("low", "nominal", "max")}
