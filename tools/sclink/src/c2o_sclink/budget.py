"""Link budget from the spacecraft side: geometry, losses, C/N0, Eb/N0 and margin.

Every function takes SI floats (m, Hz, W, K, rad) or numpy arrays of them and
returns decibel quantities in names ending ``_db``, ``_dbw``, ``_dbi``,
``_dbk`` or ``_dbhz`` (TOOL_MAP principle 5).

Method (TOOL_MAP T14)::

    C/N0  = EIRP - L_fs - L_atm - L_pol - L_point - L_impl + G/T - k
    L_fs  = 20 log10(4 pi d / lambda)                       (ITU-R P.525-4 eq. 2)
    Eb/N0 = C/N0 - 10 log10(R_b)
    margin = Eb/N0 - (required Eb/N0 uncoded - coding gain)

The second route for the margin, C/N0 - (required Eb/N0 + 10 log R_b), is
returned with every evaluation so a test can compare the two.

The conventions follow ``sim/configs/eosat1/subsystems/ttc.yaml`` so that the
EOSAT-1 numbers of volume S8 are reproduced: EIRP = transmitter power at the
antenna port + antenna gain; implementation loss sits in the loss column (not
in the requirement); the atmospheric loss is a zenith figure held constant
above a reference elevation (30 deg) and scaled by sin(30 deg)/sin(e) below
it; G/T is de-rated in steps below given elevations.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Sequence

import numpy as np

from ._core import C_LIGHT, K_BOLTZMANN

#: Boltzmann's constant in dBW/(K Hz), exact SI value (-228.5991). The EOSAT-1
#: simulator and the S8 scripts use the rounded -228.6, which moves every C/N0
#: by 0.0009 dB.
K_DBW = 10.0 * math.log10(K_BOLTZMANN)


def db(x):
    return 10.0 * np.log10(x)


def wavelength(f_hz):
    return C_LIGHT / np.asarray(f_hz, dtype=float)


# ------------------------------------------------------------------ geometry
def slant_range(el_rad, alt_m, r_earth_m):
    """Spherical-Earth slant range from a station at elevation ``el`` to a satellite at ``alt``."""
    el = np.asarray(el_rad, dtype=float)
    r = r_earth_m + alt_m
    return np.sqrt(r ** 2 - (r_earth_m * np.cos(el)) ** 2) - r_earth_m * np.sin(el)


def slant_range_law_of_cosines(el_rad, alt_m, r_earth_m):
    """Second route: d from the Earth-central angle lambda by the law of cosines."""
    el = np.asarray(el_rad, dtype=float)
    eta = nadir_angle(el, alt_m, r_earth_m)
    lam = np.pi / 2 - el - eta
    r = r_earth_m + alt_m
    return np.sqrt(r ** 2 + r_earth_m ** 2 - 2 * r * r_earth_m * np.cos(lam))


def nadir_angle(el_rad, alt_m, r_earth_m):
    """Angle at the spacecraft between nadir and the station (rad)."""
    return np.arcsin(r_earth_m * np.cos(np.asarray(el_rad, dtype=float)) / (r_earth_m + alt_m))


def earth_central_angle(el_rad, alt_m, r_earth_m):
    return np.pi / 2 - np.asarray(el_rad, dtype=float) - nadir_angle(el_rad, alt_m, r_earth_m)


def elevation_from_nadir(eta_rad, alt_m, r_earth_m):
    """Inverse of :func:`nadir_angle` (eta below the Earth's angular radius)."""
    return np.arccos(np.sin(np.asarray(eta_rad, dtype=float)) * (r_earth_m + alt_m) / r_earth_m)


def max_range_rate(el_rad, alt_m, r_earth_m, mu=3.986004418e14):
    """Range rate at elevation ``el`` on an overhead pass, non-rotating Earth: v R cos e / (R + h)."""
    v = math.sqrt(mu / (r_earth_m + alt_m))
    return v * r_earth_m * np.cos(np.asarray(el_rad, dtype=float)) / (r_earth_m + alt_m)


def overhead_pass_duration(min_el_rad, alt_m, r_earth_m, mu=3.986004418e14):
    """Duration of an overhead pass above ``min_el`` (non-rotating Earth): 2 lambda / n."""
    lam = float(earth_central_angle(min_el_rad, alt_m, r_earth_m))
    n = math.sqrt(mu / (r_earth_m + alt_m) ** 3)
    return 2 * lam / n


# ------------------------------------------------------------------ path loss
def fspl_db(d_m, f_hz):
    """Free-space path loss 20 log10(4 pi d / lambda) (ITU-R P.525-4, eq. 2 for isotropic antennas)."""
    return 20.0 * np.log10(4 * np.pi * np.asarray(d_m, dtype=float) * np.asarray(f_hz, dtype=float) / C_LIGHT)


def fspl_db_p525(d_m, f_hz):
    """ITU-R P.525-4 eq. (4) with its rounded constant: 32.4 + 20 log f[MHz] + 20 log d[km]."""
    return 32.4 + 20 * np.log10(np.asarray(f_hz, dtype=float) / 1e6) + 20 * np.log10(np.asarray(d_m, dtype=float) / 1e3)


# ------------------------------------------------------------------ losses that depend on elevation
@dataclass(frozen=True)
class Atmosphere:
    """Atmospheric loss law.

    * ``cosec``: ``zenith_db`` held constant at and above ``ref_elevation_rad``
      and scaled by sin(ref)/sin(e) below it (the EOSAT-1 ttc.yaml law; with
      ``ref_elevation_rad = pi/2`` it is the plain cosecant law).
    * ``constant``: ``zenith_db`` at every elevation.
    * ``itu``: ITU-R P.676 gaseous + P.618 rain loss, imported from SpaceCDF's
      MIT ``spacecdf_common.physics.link_budget`` (reduced-order fits; an
      engineering estimate in this tool, see VALIDATION.md).
    """
    model: str = "cosec"
    zenith_db: float = 0.0
    ref_elevation_rad: float = math.radians(30.0)
    rain_rate_mm_h: float = 0.0
    rain_height_m: float = 4000.0
    polarisation: str = "circular"

    def loss_db(self, el_rad, f_hz):
        el = np.asarray(el_rad, dtype=float)
        if self.model == "constant":
            return np.full_like(el, self.zenith_db, dtype=float)
        if self.model == "cosec":
            s_ref = math.sin(self.ref_elevation_rad)
            return np.where(el >= self.ref_elevation_rad, self.zenith_db,
                            self.zenith_db * s_ref / np.sin(np.maximum(el, 1e-6)))
        if self.model == "itu":
            lb = spacecdf_link_budget()
            f_ghz = float(f_hz) / 1e9
            fn = np.vectorize(lambda e: lb.itu_r_p676_gas_loss_db(f_ghz, math.degrees(e))
                              + lb.itu_r_p618_rain_loss_db(f_ghz, math.degrees(e), self.rain_rate_mm_h,
                                                           self.rain_height_m / 1e3, self.polarisation))
            return fn(el)
        raise ValueError(f"unknown atmosphere model {self.model!r} (cosec, constant, itu)")


def spacecdf_link_budget():
    """Import SpaceCDF's MIT link-budget module (TOOL_MAP section 0: reuse, do not re-implement)."""
    try:
        from spacecdf_common.physics import link_budget as lb  # type: ignore
        return lb
    except ImportError:
        pass
    import importlib.util
    import sys
    from ._core import c2o_core  # noqa: F401
    from c2o_core import eosat1
    root = eosat1.find_repo_root()
    path = None if root is None else root / "design/packages/spacecdf-common/src/spacecdf_common/physics/link_budget.py"
    if path is None or not path.is_file():
        raise ImportError("the itu atmosphere model needs SpaceCDF's spacecdf-common "
                          "(pip install c2o-sclink[itu]) or a C2O checkout with design/")
    spec = importlib.util.spec_from_file_location("_spacecdf_link_budget", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@dataclass(frozen=True)
class GtDerate:
    """Receive G/T de-rate in steps: ``steps`` is a list of (below_elevation_rad, derate_db);
    the step with the lowest threshold above the elevation applies."""
    steps: tuple[tuple[float, float], ...] = ()

    def derate_db(self, el_rad):
        el = np.asarray(el_rad, dtype=float)
        out = np.zeros_like(el, dtype=float)
        for below, d in sorted(self.steps, key=lambda s: -s[0]):   # widest first, narrower overwrite
            out = np.where(el < below, d, out)
        return out


# ------------------------------------------------------------------ the link
@dataclass(frozen=True)
class Receiver:
    """Receive end: either ``g_t_dbk`` given, or ``gain_dbi`` and ``tsys_k`` (then G/T = G - 10 log T)."""
    g_t_dbk: float | None = None
    gain_dbi: float | None = None
    tsys_k: float | None = None

    def gt_dbk(self) -> float:
        if self.g_t_dbk is not None:
            return float(self.g_t_dbk)
        if self.gain_dbi is None or self.tsys_k is None:
            raise ValueError("receiver needs g_t_dbk, or gain_dbi and tsys_k")
        return float(self.gain_dbi) - 10 * math.log10(self.tsys_k)


@dataclass(frozen=True)
class Tier:
    """One rung of a rate ladder."""
    name: str
    rate_bps: float
    coding_gain_db: float = 0.0
    modulation: str = "BPSK"
    coding: str = ""
    min_elevation_rad: float = 0.0


@dataclass(frozen=True)
class Link:
    """One direction of one link. ``tx_power_dbw`` is the RF power at the antenna port
    (after the PA and before the antenna, as ttc.yaml's ``eirp_dbw``)."""
    name: str
    freq_hz: float
    tx_power_dbw: float
    tx_gain_dbi: float
    rx: Receiver
    alt_m: float
    r_earth_m: float
    tx_loss_db: float = 0.0
    atmosphere: Atmosphere = field(default_factory=Atmosphere)
    pol_loss_db: float = 0.0
    impl_loss_db: float = 0.0
    pointing_loss_db: float = 0.0
    other_loss_db: float = 0.0
    gt_derate: GtDerate = field(default_factory=GtDerate)
    required_ebn0_db: float = 9.6
    direction: str = "downlink"

    def with_(self, **kw) -> "Link":
        return replace(self, **kw)

    @property
    def eirp_dbw(self) -> float:
        return self.tx_power_dbw - self.tx_loss_db + self.tx_gain_dbi


def evaluate(link: Link, el_rad, tier: Tier, tx_gain_dbi=None, rx_gain_offset_db=0.0) -> dict:
    """Design-control table of ``link`` at elevation(s) ``el_rad`` for ``tier``.

    ``tx_gain_dbi`` overrides the transmit antenna gain (for example the
    attitude-dependent gain of a pattern toward the station, an array the same
    shape as ``el_rad``). ``rx_gain_offset_db`` adds to the receive G/T (for a
    spacecraft receive pattern on the uplink). Returns arrays (or floats).
    """
    el = np.asarray(el_rad, dtype=float)
    g_tx = link.tx_gain_dbi if tx_gain_dbi is None else np.asarray(tx_gain_dbi, dtype=float)
    eirp = link.tx_power_dbw - link.tx_loss_db + g_tx
    d = slant_range(el, link.alt_m, link.r_earth_m)
    lfs = fspl_db(d, link.freq_hz)
    latm = link.atmosphere.loss_db(el, link.freq_hz)
    gt = link.rx.gt_dbk() - link.gt_derate.derate_db(el) + rx_gain_offset_db
    losses = link.pol_loss_db + link.pointing_loss_db + link.impl_loss_db + link.other_loss_db
    cn0 = eirp - lfs - latm - losses + gt - K_DBW
    rate_db = 10 * math.log10(tier.rate_bps)
    ebn0 = cn0 - rate_db
    req = link.required_ebn0_db - tier.coding_gain_db
    margin = ebn0 - req
    margin_cn0 = cn0 - (req + rate_db)
    out = {
        "elevation_deg": np.degrees(el), "range_km": d / 1e3, "eirp_dbw": eirp, "fspl_db": lfs,
        "atm_db": latm, "pol_db": link.pol_loss_db, "pointing_db": link.pointing_loss_db,
        "impl_db": link.impl_loss_db, "other_db": link.other_loss_db, "gt_dbk": gt,
        "k_dbw": K_DBW, "cn0_dbhz": cn0, "rate_dbhz": rate_db, "ebn0_db": ebn0,
        "required_ebn0_db": req, "margin_db": margin, "margin_cn0_route_db": margin_cn0,
        # isotropic received power at the receive antenna (EIRP - path - atmosphere - pol)
        "received_isotropic_dbw": eirp - lfs - latm - link.pol_loss_db,
    }
    if link.rx.gain_dbi is not None:
        out["received_power_dbm"] = (eirp - lfs - latm - link.pol_loss_db - link.pointing_loss_db
                                     + link.rx.gain_dbi + rx_gain_offset_db + 30.0)
        # the same with the implementation loss taken as a power loss (the S8 N3 convention)
        out["received_power_with_impl_dbm"] = out["received_power_dbm"] - link.impl_loss_db
    if el.ndim == 0:
        out = {k: (float(v) if isinstance(v, (np.ndarray, np.floating)) else v) for k, v in out.items()}
    return out


def margin_db(link: Link, el_rad, tier: Tier, **kw):
    return evaluate(link, el_rad, tier, **kw)["margin_db"]


def minimum_over_elevation(link: Link, tier: Tier, el_lo_rad: float, el_hi_rad: float = math.pi / 2,
                           step_rad: float = math.radians(0.05), gain_fn=None) -> tuple[float, float]:
    """(elevation rad, margin dB) of the minimum margin on a grid (steps of G/T de-rate make it
    discontinuous, so a grid search, not an optimiser). ``gain_fn(el)`` gives the transmit gain."""
    grid = np.arange(el_lo_rad, el_hi_rad + step_rad / 2, step_rad)
    m = evaluate(link, grid, tier, tx_gain_dbi=None if gain_fn is None else gain_fn(grid))["margin_db"]
    k = int(np.argmin(m))
    return float(grid[k]), float(m[k])


def max_rate_bps(link: Link, el_rad: float, coding_gain_db: float, margin_required_db: float = 0.0,
                 tx_gain_dbi=None) -> float:
    """Highest information rate that keeps ``margin_required_db`` at ``el_rad``."""
    t = Tier("probe", 1.0, coding_gain_db)
    m1 = float(margin_db(link, el_rad, t, tx_gain_dbi=tx_gain_dbi))   # margin at 1 bit/s
    return 10 ** ((m1 - margin_required_db) / 10)


def ladder_table(link_for_station, tiers: Sequence[Tier], stations: Sequence[str],
                 elevations_rad: Sequence[float]) -> dict:
    """{elevation_deg: {station: {tier: margin_db}}}; ``link_for_station(name) -> Link``."""
    out = {}
    for el in elevations_rad:
        out[round(math.degrees(el), 6)] = {
            s: {t.name: float(margin_db(link_for_station(s), el, t)) for t in tiers} for s in stations}
    return out
