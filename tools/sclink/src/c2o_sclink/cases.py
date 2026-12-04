"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.sclink.budget/1``  link budget per station, rung and elevation; minimum
  over elevation; design-control table; attitude-dependent margin with a pattern
* ``c2o.sclink.antenna/1`` antenna patterns, directivity, patch design, switched
  or split pairs on the body, antenna temperature
* ``c2o.sclink.volume/1``  station contacts from the TLE and data volume per pass and per day
* ``c2o.sclink.stats/1``   worst-case, RSS and statistical margin

Quantities are strings with units (``"2200 MHz"``, ``"2 W"``, ``"513 km"``,
``"5 deg"``, ``"800 K"``, ``"16 kbps"``) or ``{eosat1: <file.yaml:key>}``
references; decibel values are bare numbers in keys ending ``_db``, ``_dbi``,
``_dbw``, ``_dbk``. ``from_eosat1: downlink | uplink | beacon`` fills the
link, orbit, ladder and stations from ``sim/configs/eosat1`` (read-only); any
key given in the case overrides it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from . import antenna as A
from . import budget as B
from . import modcod as M
from . import noise as N
from . import stats as S
from ._core import casefile, i18n, numbers, units
from .methods import status as method_status


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    methods: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def estimates(self) -> list[str]:
        return [m for m in self.methods if method_status(m) != "benchmarked"]

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "methods": {m: method_status(m) for m in self.methods},
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": _plain(self.data)}


def _plain(x):
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items() if not str(k).startswith("_")}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return [_plain(v) for v in x.tolist()]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


# ------------------------------------------------------------------ helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path, Any]:
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw) or raw.get("from_eosat1"):
        from . import eosat1io
        cfg = eosat1io.load(eosat1_root)
    doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent, cfg


def _q(value, dim: str, key: str) -> float:
    """A quantity: a number already in SI (an EOSAT-1 reference) or a string with units."""
    if isinstance(value, bool):
        raise CaseError(f"{key}: not a quantity")
    if isinstance(value, (int, float)):
        if dim in ("dimensionless",):
            return float(value)
        raise CaseError(i18n.t("sclink.err.unit", None, key=key, value=value))
    try:
        return units.parse(value, dim)
    except units.UnitError as exc:
        raise CaseError(f"{key}: {exc}") from None


def _qr(value, raw, dim, key):
    """Quantity that may be a resolved {eosat1: ...} reference (raw is the dict)."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    return _q(value, dim, key)


def _keys(d: dict, allowed: set[str], where: str):
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def _row(res: CaseResult, label, value, unit, inputs, check, method):
    est = method_status(method) != "benchmarked"
    res.rows.append(numbers.NumberRow(
        value=float(value), unit=unit, label=label, tool=TOOL, version=__version__,
        inputs_sha=numbers.inputs_sha(inputs), check=check,
        kind="estimated" if est else "calculated",
        basis=i18n.t("sclink.engineering_estimate", "en") if est else ""))
    if method not in res.methods:
        res.methods.append(method)


def _use(res: CaseResult, *methods):
    for m in methods:
        if m not in res.methods:
            res.methods.append(m)


# ------------------------------------------------------------------ link construction
LINK_KEYS = {"frequency", "tx_power", "tx_power_dbw", "tx_gain_dbi", "tx_loss_db", "rx", "atmosphere",
             "polarization_loss_db", "implementation_loss_db", "pointing_loss_db", "other_loss_db",
             "gt_derate", "required_ebn0_db", "direction", "name"}
RX_KEYS = {"g_t_dbk", "gain_dbi", "tsys", "noise"}
NOISE_KEYS = {"t_ant", "feed_loss_db", "nf_db", "plane"}
ATM_KEYS = {"model", "zenith_db", "reference_elevation", "rain_rate_mm_h", "rain_height", "polarisation"}


def _atmosphere(d: dict) -> B.Atmosphere:
    _keys(d, ATM_KEYS, "link.atmosphere")
    return B.Atmosphere(d.get("model", "cosec"), float(d.get("zenith_db", 0.0)),
                        _q(d.get("reference_elevation", "30 deg"), "angle", "atmosphere.reference_elevation"),
                        float(d.get("rain_rate_mm_h", 0.0)),
                        _q(d.get("rain_height", "4 km"), "length", "atmosphere.rain_height"),
                        d.get("polarisation", "circular"))


def _receiver(d: dict, res: CaseResult | None = None) -> tuple[B.Receiver, dict]:
    _keys(d, RX_KEYS, "link.rx")
    info = {}
    if "g_t_dbk" in d:
        return B.Receiver(g_t_dbk=float(d["g_t_dbk"])), info
    if "noise" in d:
        n = d["noise"]
        _keys(n, NOISE_KEYS, "link.rx.noise")
        t_ant = _q(n["t_ant"], "temperature", "rx.noise.t_ant")
        plane = n.get("plane", "port")
        ts = N.tsys(t_ant, float(n["feed_loss_db"]), float(n["nf_db"]), plane)
        info = {"t_ant_k": t_ant, "t_rx_k": N.nf_to_temp(float(n["nf_db"])), "plane": plane,
                "tsys_input_k": N.tsys(t_ant, float(n["feed_loss_db"]), float(n["nf_db"]), "input"),
                "tsys_port_k": N.tsys(t_ant, float(n["feed_loss_db"]), float(n["nf_db"]), "port"),
                "feed_loss_db": float(n["feed_loss_db"])}
        if res is not None:
            _use(res, "noise")
        return B.Receiver(gain_dbi=float(d["gain_dbi"]), tsys_k=ts), info
    return B.Receiver(gain_dbi=float(d["gain_dbi"]), tsys_k=_q(d["tsys"], "temperature", "rx.tsys")), info


def _apply_link(base: B.Link | None, d: dict, orbit: tuple[float, float], res) -> tuple[B.Link, dict]:
    _keys(d, LINK_KEYS, "link")
    kw = {}
    info = {}
    if "frequency" in d:
        kw["freq_hz"] = _q(d["frequency"], "frequency", "link.frequency")
    if "tx_power_dbw" in d:
        kw["tx_power_dbw"] = float(d["tx_power_dbw"])
    elif "tx_power" in d:
        kw["tx_power_dbw"] = 10 * math.log10(_q(d["tx_power"], "power", "link.tx_power"))
    for k_case, k_link in (("tx_gain_dbi", "tx_gain_dbi"), ("tx_loss_db", "tx_loss_db"),
                           ("polarization_loss_db", "pol_loss_db"), ("implementation_loss_db", "impl_loss_db"),
                           ("pointing_loss_db", "pointing_loss_db"), ("other_loss_db", "other_loss_db"),
                           ("required_ebn0_db", "required_ebn0_db")):
        if k_case in d:
            kw[k_link] = float(d[k_case])
    if "rx" in d:
        kw["rx"], info = _receiver(d["rx"], res)
    if "atmosphere" in d:
        kw["atmosphere"] = _atmosphere(d["atmosphere"])
    if "gt_derate" in d:
        kw["gt_derate"] = B.GtDerate(tuple((_q(s["below"], "angle", "gt_derate.below"), float(s["db"]))
                                           for s in d["gt_derate"]))
    for k in ("direction", "name"):
        if k in d:
            kw[k] = d[k]
    kw["alt_m"], kw["r_earth_m"] = orbit
    if base is None:
        need = {"freq_hz", "tx_power_dbw", "rx"} - set(kw)
        if need:
            raise CaseError(i18n.t("sclink.err.link_missing", None, keys=", ".join(sorted(need))))
        kw.setdefault("tx_gain_dbi", 0.0)
        kw.setdefault("name", "link")
        return B.Link(**kw), info
    return replace(base, **kw), info


def _tiers(lst) -> list[B.Tier]:
    out = []
    for i, t in enumerate(lst):
        _keys(t, {"name", "rate", "coding_gain_db", "coding", "modulation", "min_elevation"}, f"tiers[{i}]")
        cg = t.get("coding_gain_db")
        if cg is None and t.get("coding"):
            cg = M.coding_gain_db(t["coding"])[0]
        out.append(B.Tier(t["name"], _q(t["rate"], "data_rate", f"tiers[{i}].rate"), float(cg or 0.0),
                          t.get("modulation", "BPSK"), t.get("coding", ""),
                          _q(t.get("min_elevation", "0 deg"), "angle", f"tiers[{i}].min_elevation")))
    return out


@dataclass
class LinkSetup:
    base: B.Link
    tiers: list[B.Tier]
    stations: dict[str, float | None]        # name -> G/T (None: the link's own receiver)
    orbit: tuple[float, float]
    sources: dict
    rx_info: dict
    preset: str | None

    def for_station(self, name: str) -> B.Link:
        gt = self.stations.get(name)
        if gt is None:
            return self.base
        return replace(self.base, rx=B.Receiver(g_t_dbk=gt))


def build_link(case: dict, cfg, res: CaseResult) -> LinkSetup:
    preset = case.get("from_eosat1")
    sources: dict = {}
    base, tiers, stations, orbit = None, [], {}, None
    if preset:
        from . import eosat1io as E
        orbit = E.orbit(cfg, sources)
        if preset == "downlink":
            gts = E.station_gt(cfg, sources)
            p_w = _q(case["tx_power"], "power", "tx_power") if "tx_power" in case else None
            base = E.downlink(cfg, next(iter(gts.values())), p_w, sources)
            tiers = E.tiers(cfg, sources)
            stations = dict(gts)
        elif preset == "beacon":
            base, t = E.beacon(cfg, sources)
            tiers, stations = [t], {"UHF station": None}
        elif preset == "uplink":
            up = case.get("uplink") or {}
            _keys(up, {"ground_eirp_dbw", "tsys"}, "uplink")
            if "ground_eirp_dbw" not in up or "tsys" not in up:
                raise CaseError(i18n.t("sclink.err.uplink_inputs", None))
            base, t = E.uplink(cfg, float(up["ground_eirp_dbw"]), _q(up["tsys"], "temperature", "uplink.tsys"), sources)
            tiers, stations = [t], {"ground station": None}
        else:
            raise CaseError(f"from_eosat1 is downlink, uplink or beacon, not {preset!r}")
    if "orbit" in case:
        o = case["orbit"]
        _keys(o, {"altitude", "earth_radius"}, "orbit")
        raw = (case["_raw"].get("orbit") or {})
        orbit = (_qr(o["altitude"], raw.get("altitude"), "length", "orbit.altitude"),
                 _qr(o.get("earth_radius", "6371 km"), raw.get("earth_radius"), "length", "orbit.earth_radius"))
    if orbit is None:
        raise CaseError(i18n.t("sclink.err.orbit", None))
    base, rx_info = _apply_link(base, case.get("link") or {}, orbit, res)
    if "tiers" in case:
        tiers = _tiers(case["tiers"])
    if not tiers:
        raise CaseError(i18n.t("sclink.err.tiers", None))
    if "stations" in case:
        new = {}
        for s in case["stations"]:
            if isinstance(s, str):
                if s not in stations:
                    raise CaseError(f"station {s!r} not in the EOSAT-1 list {sorted(stations)}")
                new[s] = stations[s]
            else:
                _keys(s, {"name", "g_t_dbk"}, "stations[]")
                new[s["name"]] = float(s["g_t_dbk"]) if "g_t_dbk" in s else None
        stations = new
    if not stations:
        stations = {base.name: None}
    return LinkSetup(base, tiers, stations, orbit, sources, rx_info, preset)


def _pattern_gain_fn(p: dict, setup: LinkSetup):
    """Transmit gain (dBi) toward the station vs elevation for a nadir-pointed body with antennas."""
    _keys(p, {"kind", "boresight_dbi", "q", "floor_dbi", "combine", "boresights", "length_over_lambda"}, "pattern")
    kw = {k: p[k] for k in ("boresight_dbi", "q", "floor_dbi", "length_over_lambda") if k in p}
    g = A.gain_of_kind(p.get("kind", "cosq"), **kw)
    bores = p.get("boresights", [[0, 0, -1], [0, 0, 1]])
    ants = [A.BodyAntenna(f"a{i}", tuple(b), g) for i, b in enumerate(bores)]
    alt, re = setup.orbit
    combine = p.get("combine", "switch")

    def fn(el):
        eta = B.nadir_angle(np.asarray(el, dtype=float), alt, re)
        return A.combined_gain_dbi(ants, A.nadir_direction(eta), combine).reshape(np.shape(el))
    return fn, ants, combine


# ------------------------------------------------------------------ budget
BUDGET_KEYS = {"from_eosat1", "link", "orbit", "tiers", "stations", "elevations", "tx_power", "uplink",
               "pattern", "minimum", "design_table", "checks", "occupied_bandwidth"}


def run_budget(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base_dir, cfg = _load(path, "c2o.sclink.budget/1", BUDGET_KEYS, eosat1_root)
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    res = CaseResult("budget", case.get("title", t("sclink.title.budget")), {})
    setup = build_link(case, cfg, res)
    _use(res, "geometry", "fspl", "budget")
    _use(res, "atm_itu" if setup.base.atmosphere.model == "itu" else "atm_cosec")
    els = [_q(e, "angle", "elevations[]") for e in case.get("elevations", ["5 deg", "10 deg", "30 deg", "90 deg"])]
    link0 = setup.base
    res.data["link"] = {"name": link0.name, "direction": link0.direction, "freq_mhz": link0.freq_hz / 1e6,
                        "tx_power_dbw": link0.tx_power_dbw, "tx_gain_dbi": link0.tx_gain_dbi,
                        "eirp_dbw": link0.eirp_dbw, "alt_km": setup.orbit[0] / 1e3,
                        "earth_radius_km": setup.orbit[1] / 1e3, "k_dbw": B.K_DBW,
                        "atmosphere": link0.atmosphere.model}
    if setup.sources:
        res.data["sources"] = setup.sources
    if setup.rx_info:
        res.data["receiver_noise"] = setup.rx_info
    # margin table
    table = {}
    trows = []
    for el in els:
        e_deg = round(math.degrees(el), 4)
        table[e_deg] = {}
        for s in setup.stations:
            lk = setup.for_station(s)
            table[e_deg][s] = {}
            for tier in setup.tiers:
                r = B.evaluate(lk, el, tier)
                table[e_deg][s][tier.name] = {"margin_db": r["margin_db"], "cn0_dbhz": r["cn0_dbhz"],
                                              "ebn0_db": r["ebn0_db"], "range_km": r["range_km"],
                                              "fspl_db": r["fspl_db"], "atm_db": r["atm_db"]}
                _row(res, f"{lk.name} {s} {tier.name} margin at {e_deg:g} deg", r["margin_db"], "dB",
                     {"link": repr(lk), "tier": repr(tier), "el": el},
                     f"C/N0 route {r['margin_cn0_route_db']:.4f} dB", "budget")
            trows.append([f"{e_deg:g}", s, f"{table[e_deg][s][setup.tiers[0].name]['range_km']:.1f}"]
                         + [f"{table[e_deg][s][tt.name]['margin_db']:.2f}" for tt in setup.tiers])
    res.data["margins"] = table
    res.tables.append(("margins", [t("sclink.h.elevation"), t("sclink.h.station"), t("sclink.h.range")]
                       + [f"{tt.name} {tt.rate_bps/1e3:g} kbit/s (dB)" for tt in setup.tiers], trows))
    # design-control table
    dct = case.get("design_table") or {}
    _keys(dct, {"station", "tier", "elevation"}, "design_table")
    st0 = dct.get("station", next(iter(setup.stations)))
    tier0 = next((x for x in setup.tiers if x.name == dct.get("tier", setup.tiers[-1].name)), setup.tiers[-1])
    el0 = _q(dct.get("elevation", case.get("elevations", ["5 deg"])[0]), "angle", "design_table.elevation")
    d = B.evaluate(setup.for_station(st0), el0, tier0)
    res.data["design_table"] = {"station": st0, "tier": tier0.name, "elevation_deg": math.degrees(el0), **d}
    lines = [("sclink.dct.eirp", d["eirp_dbw"], "dBW"), ("sclink.dct.range", d["range_km"], "km"),
             ("sclink.dct.fspl", -d["fspl_db"], "dB"), ("sclink.dct.atm", -d["atm_db"], "dB"),
             ("sclink.dct.pol", -d["pol_db"], "dB"), ("sclink.dct.point", -d["pointing_db"], "dB"),
             ("sclink.dct.impl", -d["impl_db"], "dB"), ("sclink.dct.gt", d["gt_dbk"], "dB/K"),
             ("sclink.dct.k", -d["k_dbw"], "dBW/(K Hz)"), ("sclink.dct.cn0", d["cn0_dbhz"], "dB-Hz"),
             ("sclink.dct.rate", -d["rate_dbhz"], "dB-Hz"), ("sclink.dct.ebn0", d["ebn0_db"], "dB"),
             ("sclink.dct.req", -d["required_ebn0_db"], "dB"), ("sclink.dct.margin", d["margin_db"], "dB")]
    if "received_power_dbm" in d:
        lines.append(("sclink.dct.prx", d["received_power_dbm"], "dBm"))
    res.tables.append(("design_table", [t("sclink.h.line", station=st0, tier=tier0.name,
                                          el=f"{math.degrees(el0):g}"), t("sclink.h.value"), t("sclink.h.unit")],
                       [[t(k), f"{v:+.2f}" if u != "km" else f"{v:.1f}", u] for k, v, u in lines]))
    # minimum over elevation
    mn = case.get("minimum") or {}
    _keys(mn, {"from", "step"}, "minimum")
    lo = _q(mn.get("from", case.get("elevations", ["5 deg"])[0]), "angle", "minimum.from")
    step = _q(mn.get("step", "0.05 deg"), "angle", "minimum.step")
    mins = {}
    for s in setup.stations:
        mins[s] = {}
        for tier in setup.tiers:
            e, m = B.minimum_over_elevation(setup.for_station(s), tier, lo, math.pi / 2, step)
            mins[s][tier.name] = {"elevation_deg": math.degrees(e), "margin_db": m}
    res.data["minimum_over_elevation"] = mins
    worst = min(((s, tn, v["margin_db"], v["elevation_deg"]) for s, x in mins.items() for tn, v in x.items()),
                key=lambda z: z[2])
    res.data["worst"] = {"station": worst[0], "tier": worst[1], "margin_db": worst[2], "elevation_deg": worst[3]}
    _row(res, f"{link0.name} worst margin ({worst[0]}, {worst[1]})", worst[2], "dB",
         {"link": repr(link0), "tiers": repr(setup.tiers)}, f"grid search from {math.degrees(lo):g} deg", "budget")
    # occupied bandwidth per tier
    if case.get("occupied_bandwidth", True) and any(x.coding for x in setup.tiers):
        ob = case.get("occupied_bandwidth") if isinstance(case.get("occupied_bandwidth"), dict) else {}
        _keys(ob, {"alpha", "frame_bytes", "data_field_bytes", "asm_bytes"}, "occupied_bandwidth")
        alpha = float(ob.get("alpha", 0.35))
        frame = (int(ob.get("frame_bytes", 1115)), int(ob.get("data_field_bytes", 1107)))
        bw = {}
        for x in setup.tiers:
            if not x.coding:
                continue
            sch = M.coding_scheme(x.coding)
            rs_ = M.channel_symbol_rate(x.rate_bps, x.modulation, sch["rs"], frame, sch["conv_rate"],
                                        int(ob.get("asm_bytes", 0)))
            bw[x.name] = {"symbol_rate": rs_, "occupied_bw_khz": M.occupied_bandwidth_hz(rs_, alpha) / 1e3}
            _row(res, f"{x.name} occupied bandwidth (alpha {alpha:g})", bw[x.name]["occupied_bw_khz"], "kHz",
                 {"tier": repr(x), "frame": frame, "alpha": alpha}, f"R_s = {rs_:.1f} sym/s", "occupied_bw")
        res.data["occupied_bandwidth"] = bw
    # attitude-dependent margin with a pattern
    if "pattern" in case:
        fn, ants, combine = _pattern_gain_fn(case["pattern"], setup)
        _use(res, "cosq" if case["pattern"].get("kind", "cosq") == "cosq" else "dipole", "body_gain")
        pat = {}
        for s in setup.stations:
            pat[s] = {}
            for tier in setup.tiers:
                g = fn(np.array(els))
                m = B.evaluate(setup.for_station(s), np.array(els), tier, tx_gain_dbi=g)["margin_db"]
                e, mmin = B.minimum_over_elevation(setup.for_station(s), tier, lo, math.pi / 2, step, gain_fn=fn)
                pat[s][tier.name] = {"gain_dbi": [float(x) for x in g], "margin_db": [float(x) for x in m],
                                     "minimum": {"elevation_deg": math.degrees(e), "margin_db": mmin}}
        res.data["pattern"] = {"combine": combine, "elevations_deg": [math.degrees(e) for e in els], "by_station": pat}
        prow = []
        for s, x in pat.items():
            for tn, v in x.items():
                for e, g, m in zip(els, v["gain_dbi"], v["margin_db"]):
                    prow.append([f"{math.degrees(e):g}", s, tn, f"{g:.2f}", f"{m:.2f}"])
                _row(res, f"{setup.base.name} {s} {tn} minimum margin with the pattern ({combine})",
                     v["minimum"]["margin_db"], "dB", {"pattern": case["pattern"], "tier": tn},
                     f"at {v['minimum']['elevation_deg']:.2f} deg", "body_gain")
        res.tables.append(("pattern", [t("sclink.h.elevation"), t("sclink.h.station"), t("sclink.h.tier"),
                                       t("sclink.h.gain"), t("sclink.h.margin")], prow))
    # checks
    chk = case.get("checks") or {}
    _keys(chk, {"min_margin_db", "published"}, "checks")
    if "min_margin_db" in chk:
        req = float(chk["min_margin_db"])
        res.checks.append(Check(t("sclink.chk.min_margin", req=f"{req:g}"), worst[2] >= req,
                                t("sclink.chk.min_margin_detail", m=f"{worst[2]:.2f}", s=worst[0], tier=worst[1],
                                  el=f"{worst[3]:.2f}")))
    for p in chk.get("published", []) or []:
        _keys(p, {"station", "tier", "elevation", "margin_db", "tol_db", "source"}, "checks.published[]")
        st = p.get("station", next(iter(setup.stations)))
        tr = next(x for x in setup.tiers if x.name == p.get("tier", setup.tiers[0].name))
        got = float(B.margin_db(setup.for_station(st), _q(p["elevation"], "angle", "published.elevation"), tr))
        tol = float(p.get("tol_db", 0.05))
        res.checks.append(Check(t("sclink.chk.published", st=st, tier=tr.name, el=p["elevation"]),
                                abs(got - float(p["margin_db"])) <= tol,
                                t("sclink.chk.published_detail", got=f"{got:.3f}", ref=p["margin_db"],
                                  tol=f"{tol:g}", src=p.get("source", ""))))
    return res


# ------------------------------------------------------------------ antenna
ANT_KEYS = {"antennas", "pair", "antenna_temperature", "thresholds_dbi", "from_eosat1", "checks"}


def _antenna_entry(a: dict, i: int) -> tuple[str, dict, callable]:
    _keys(a, {"name", "kind", "length", "frequency", "length_over_lambda", "boresight_dbi", "q", "floor_dbi",
              "eps_r", "thickness", "width", "patch_length", "gain_dbi"}, f"antennas[{i}]")
    kind = a["kind"].lower()
    name = a.get("name", f"{kind}{i}")
    out: dict = {"kind": kind}
    if kind == "dipole":
        if "length_over_lambda" in a:
            lol = float(a["length_over_lambda"])
        else:
            f = _q(a["frequency"], "frequency", f"antennas[{i}].frequency")
            lol = _q(a["length"], "length", f"antennas[{i}].length") * f / A.C_LIGHT
        g = lambda th, lol=lol: A.dipole(th, lol)
        out.update({"length_over_lambda": lol, "directivity_numeric": A.directivity(g),
                    "radiation_resistance_ohm": A.dipole_radiation_resistance(lol),
                    "input_resistance_ohm": A.dipole_input_resistance(lol)})
        if abs(lol - 0.5) < 1e-9:
            out["directivity_closed"] = A.halfwave_directivity_closed()
            out["radiation_resistance_closed_ohm"] = A.halfwave_resistance_closed()
        out["hpbw_deg"] = math.degrees(A.hpbw_numeric(g))
        return name, out, g
    if kind == "short_dipole":
        out.update({"directivity_numeric": A.directivity(A.short_dipole), "directivity_closed": 1.5,
                    "hpbw_deg": math.degrees(A.hpbw_numeric(A.short_dipole))})
        return name, out, A.short_dipole
    if kind == "hemisphere":
        out.update({"directivity_numeric": A.directivity(A.hemisphere), "directivity_closed": 2.0})
        return name, out, A.hemisphere
    if kind == "cosq":
        q = float(a["q"]) if "q" in a else A.cosq_q(float(a["boresight_dbi"]))
        fl = a.get("floor_dbi")
        g = lambda th, q=q, fl=fl: A.cosq(th, q, fl)
        out.update({"q": q, "directivity_closed": 2 * (q + 1), "directivity_numeric_no_floor":
                    A.directivity(lambda th: A.cosq(th, q)), "directivity_numeric": A.directivity(g),
                    "hpbw_deg": math.degrees(A.cosq_hpbw(q)), "floor_dbi": fl})
        return name, out, g
    if kind == "patch":
        f = _q(a["frequency"], "frequency", f"antennas[{i}].frequency")
        er = float(a["eps_r"])
        h = _q(a["thickness"], "length", f"antennas[{i}].thickness")
        w = _q(a["width"], "length", f"antennas[{i}].width") if "width" in a else None
        dsg = A.patch_design(f, er, h, w)
        length = _q(a["patch_length"], "length", f"antennas[{i}].patch_length") if "patch_length" in a else dsg.length_m
        out.update({"design": dsg.as_dict(), "length_used_mm": length * 1e3,
                    "resonance_check_mhz": A.patch_resonance(dsg.width_m, length, er, h) / 1e6})
        out.update(A.patch_summary(dsg.width_m, length, er, h, f))
        out["directivity_numeric"] = 10 ** (out["directivity_dbi"] / 10)
        q = A.cosq_q(out["directivity_dbi"])
        return name, out, (lambda th, q=q: A.cosq(th, q))
    if kind == "isotropic":
        g = A.gain_of_kind("isotropic", gain_dbi=float(a.get("gain_dbi", 0.0)))
        out.update({"directivity_numeric": A.directivity(g)})
        return name, out, g
    raise CaseError(f"antennas[{i}]: kind is dipole, short_dipole, hemisphere, cosq, patch or isotropic")


def run_antenna(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base_dir, cfg = _load(path, "c2o.sclink.antenna/1", ANT_KEYS, eosat1_root)
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    res = CaseResult("antenna", case.get("title", t("sclink.title.antenna")), {})
    thresholds = [float(x) for x in case.get("thresholds_dbi", [3.0, 0.0])]
    gains = {}
    rows = []
    for i, a in enumerate(case.get("antennas", [])):
        name, out, g = _antenna_entry(a, i)
        gains[name] = g
        kind = out["kind"]
        method = {"dipole": "dipole", "short_dipole": "dipole", "hemisphere": "cosq", "cosq": "cosq",
                  "patch": "patch_two_slot", "isotropic": "cosq"}[kind]
        _use(res, method)
        if kind == "patch":
            _use(res, "patch_design")
            for k, lbl in (("width_mm", "width"), ("length_mm", "length"), ("eps_eff", "eps_eff")):
                _row(res, f"{name} patch {lbl}", out["design"][k], "mm" if k != "eps_eff" else "-",
                     a, f"resonance of W x L by the second formula {out['resonance_check_mhz']:.2f} MHz",
                     "patch_design")
        if kind == "cosq":
            for th_ in thresholds:
                if th_ < 10 * math.log10(out["directivity_closed"]):
                    out.setdefault("angle_for_gain_deg", {})[th_] = math.degrees(A.cosq_angle_for_gain(th_, out["q"]))
        d_dbi = 10 * math.log10(out["directivity_numeric"])
        out["directivity_dbi"] = d_dbi
        chk_txt = (f"closed form {10*math.log10(out['directivity_closed']):.4f} dBi" if "directivity_closed" in out
                   else "numerical only")
        _row(res, f"{name} directivity", d_dbi, "dBi", a, chk_txt, method)
        if "radiation_resistance_ohm" in out:
            _row(res, f"{name} radiation resistance", out["radiation_resistance_ohm"], "ohm", a,
                 f"closed form {out.get('radiation_resistance_closed_ohm', float('nan')):.3f} ohm", "dipole")
        res.data[name] = out
        rows.append([name, kind, f"{d_dbi:.3f}",
                     f"{10*math.log10(out['directivity_closed']):.3f}" if "directivity_closed" in out else "-",
                     f"{out['hpbw_deg']:.1f}" if "hpbw_deg" in out else "-",
                     f"{out['radiation_resistance_ohm']:.2f}" if "radiation_resistance_ohm" in out else "-"])
    res.tables.append(("antennas", [t("sclink.h.antenna"), t("sclink.h.kind"), t("sclink.h.d_num"),
                                    t("sclink.h.d_closed"), t("sclink.h.hpbw"), t("sclink.h.rr")], rows))
    if "pair" in case:
        p = case["pair"]
        _keys(p, {"antenna", "boresights", "combine", "from_eosat1"}, "pair")
        g = gains[p["antenna"]]
        if p.get("from_eosat1"):
            from . import eosat1io as E
            bores = [tuple(x["boresight"]) for x in E.antennas(cfg) if x.get("kind") == "patch"]
        else:
            bores = [tuple(b) for b in p.get("boresights", [[0, 0, 1], [0, 0, -1]])]
        ants = [A.BodyAntenna(f"{p['antenna']}#{i}", b, g) for i, b in enumerate(bores)]
        combine = p.get("combine", "switch")
        _use(res, "body_gain")

        def gfun(th):
            dirs = np.stack([np.sin(th), np.zeros_like(th), np.cos(th)], axis=-1)
            return A.combined_gain_dbi(ants, dirs, combine)
        st = A.sphere_statistics(gfun, thresholds)
        st["boresights"] = [list(b) for b in bores]
        st["combine"] = combine
        res.data["pair"] = st
        for th_, fr in st["fraction_below"].items():
            _row(res, f"pair ({combine}) fraction of sphere below {th_:g} dBi", fr, "-",
                 {"pair": p, "boresights": st["boresights"]}, "area-weighted, 3601 theta points", "body_gain")
        res.tables.append(("pair", [t("sclink.h.threshold"), t("sclink.h.fraction")],
                           [[f"{k:g}", f"{v:.3f}"] for k, v in st["fraction_below"].items()]
                           + [[t("sclink.h.min_gain"), f"{st['min_gain_dbi']:.2f}"]]))
    if "antenna_temperature" in case:
        at = case["antenna_temperature"]
        _keys(at, {"antenna", "altitude", "earth_radius", "t_earth", "t_sky", "boresight"}, "antenna_temperature")
        raw = case["_raw"].get("antenna_temperature") or {}
        r = N.antenna_temperature(gains[at["antenna"]], _qr(at["altitude"], raw.get("altitude"), "length", "altitude"),
                                  _qr(at.get("earth_radius", "6371 km"), raw.get("earth_radius"), "length", "earth_radius"),
                                  at.get("boresight", "nadir"),
                                  _q(at.get("t_earth", "290 K"), "temperature", "t_earth"),
                                  _q(at.get("t_sky", "10 K"), "temperature", "t_sky"))
        res.data["antenna_temperature"] = r
        _use(res, "antenna_temperature")
        _row(res, f"{at['antenna']} antenna temperature ({at.get('boresight', 'nadir')})", r["t_ant_k"], "K", at,
             f"Earth fraction {r['earth_fraction']:.3f}; limit full Earth fill = T_earth", "antenna_temperature")
    return res


# ------------------------------------------------------------------ volume
VOLUME_KEYS = {"from_eosat1", "link", "orbit", "tiers", "stations", "tx_power", "start", "duration", "step",
               "margin_policy_db", "fixed_tier", "pattern", "checks"}


def run_volume(path, eosat1_root=None, lang=None) -> CaseResult:
    from . import contacts as C
    from . import eosat1io as E
    case, base_dir, cfg = _load(path, "c2o.sclink.volume/1", VOLUME_KEYS, eosat1_root)
    if cfg is None:
        raise CaseError(i18n.t("sclink.err.volume_eosat1", lang))
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    res = CaseResult("volume", case.get("title", t("sclink.title.volume")), {})
    setup = build_link(case, cfg, res)
    _use(res, "contacts", "data_volume", "budget")
    o = cfg.orbit
    start = o.epoch if "start" not in case else datetime.fromisoformat(str(case["start"]).replace("Z", "+00:00"))
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    dur = _q(case.get("duration", "24 h"), "time", "duration")
    step = _q(case.get("step", "2 s"), "time", "step")
    sts = [s for s in E.stations(cfg) if s.name in setup.stations]
    gain_fn = _pattern_gain_fn(case["pattern"], setup)[0] if "pattern" in case else None
    r = C.data_volume(o.tle1, o.tle2, start, dur, step, sts, setup.for_station, setup.tiers,
                      float(case.get("margin_policy_db", 3.0)), case.get("fixed_tier"), gain_fn)
    passes = r.pop("passes")
    r.pop("_series")
    res.data.update(r)
    res.data["passes"] = [{"station": p.station, "start_s": p.t_start_s, "duration_s": p.duration_s,
                           "max_elevation_deg": p.max_elevation_deg, "volume_mbit": p.volume_bits / 1e6,
                           "rung_time_s": p.rung_time_s} for p in passes]
    rows = []
    for s, v in r["per_station"].items():
        rows.append([s, v["passes"], f"{v['mean_pass_s']:.0f}", f"{v['max_elevation_deg']:.1f}",
                     f"{v['volume_bits']/8e6/(dur/86400):.2f}"])
    res.tables.append(("stations", [t("sclink.h.station"), t("sclink.h.passes"), t("sclink.h.mean_pass"),
                                    t("sclink.h.max_el"), t("sclink.h.mb_day")], rows))
    inp = {"tle": [o.tle1, o.tle2], "start": start.isoformat(), "dur": dur, "step": step,
           "tiers": repr(setup.tiers), "policy": case.get("margin_policy_db", 3.0)}
    _row(res, "complete passes (all stations)", r["passes_complete"], "-", inp,
         f"over {dur/3600:g} h at {step:g} s steps", "contacts")
    _row(res, "passes per day", r["passes_per_day"], "1/d", inp, "complete passes / days", "contacts")
    _row(res, "mean pass duration", r["mean_pass_s"], "s", inp, "complete passes", "contacts")
    _row(res, "downlink volume per day (best station)", r["volume_bits_per_day_best_station"] / 8e6, "MB/d", inp,
         "sum of per-station volumes is an upper bound", "data_volume")
    _row(res, "mean volume per pass", r["mean_volume_bits_per_pass"] / 8e6, "MB", inp, "", "data_volume")
    chk = case.get("checks") or {}
    _keys(chk, {"passes_complete", "min_volume_per_day"}, "checks")
    if "passes_complete" in chk:
        e = chk["passes_complete"]
        ok = abs(r["passes_complete"] - int(e["expected"])) <= int(e.get("tol", 0))
        res.checks.append(Check(t("sclink.chk.passes"), ok,
                                t("sclink.chk.passes_detail", got=r["passes_complete"], ref=e["expected"],
                                  src=e.get("source", ""))))
    if "min_volume_per_day" in chk:
        need = _q(chk["min_volume_per_day"], "data", "checks.min_volume_per_day")
        got = r["volume_bits_per_day_best_station"]
        res.checks.append(Check(t("sclink.chk.volume"), got >= need,
                                t("sclink.chk.volume_detail", got=f"{got/8e6:.1f}", need=f"{need/8e6:.1f}")))
    return res


# ------------------------------------------------------------------ statistics
STATS_KEYS = {"design_margin_db", "from_budget", "n_sigma", "samples", "seed", "tolerances", "checks"}


def run_stats(path, eosat1_root=None, lang=None) -> CaseResult:
    case, base_dir, cfg = _load(path, "c2o.sclink.stats/1", STATS_KEYS, eosat1_root)
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    res = CaseResult("stats", case.get("title", t("sclink.title.stats")), {})
    if "design_margin_db" in case:
        design = float(case["design_margin_db"])
        origin = "case file"
    elif "from_budget" in case:
        fb = case["from_budget"]
        _keys(fb, {"case", "station", "tier", "elevation"}, "from_budget")
        bpath = (base_dir / fb["case"]).resolve()
        bcase, _, bcfg = _load(bpath, "c2o.sclink.budget/1", BUDGET_KEYS, eosat1_root)
        setup = build_link(bcase, bcfg, res)
        tier = next(x for x in setup.tiers if x.name == fb["tier"])
        st = fb.get("station", next(iter(setup.stations)))
        design = float(B.margin_db(setup.for_station(st), _q(fb["elevation"], "angle", "from_budget.elevation"), tier))
        origin = f"{fb['case']}: {st} {tier.name} at {fb['elevation']}"
        _use(res, "budget")
    else:
        raise CaseError(i18n.t("sclink.err.stats_design", lang))
    tols = []
    for i, x in enumerate(case.get("tolerances", [])):
        _keys(x, {"line", "favourable_db", "adverse_db", "distribution"}, f"tolerances[{i}]")
        tols.append(S.Tolerance(x["line"], float(x["favourable_db"]), float(x["adverse_db"]),
                                x.get("distribution", "uniform")))
    n_sigma = float(case.get("n_sigma", 2.0))
    r = S.analyse(design, tols, n_sigma, int(case.get("samples", 1_000_000)), int(case.get("seed", 1)))
    r["design_from"] = origin
    res.data.update(r)
    res.data["tolerances"] = [{"line": x.line, "favourable_db": x.favourable_db, "adverse_db": x.adverse_db,
                               "distribution": x.distribution, "mean_db": x.moments()[0], "variance_db2": x.moments()[1]}
                              for x in tols]
    _use(res, "stats")
    inp = {"design": design, "tol": [repr(x) for x in tols], "n": n_sigma, "seed": r["seed"]}
    for k, lbl in (("worst_case_db", "worst case"), ("rss_adverse_db", "design - RSS of adverse"),
                   ("mean_db", "mean"), ("sigma_db", "sigma"), ("mean_minus_n_sigma_db", f"mean - {n_sigma:g} sigma")):
        chk = (f"Monte Carlo {r.get('mc_mean_db', float('nan')):.3f} dB" if k == "mean_db" else
               f"Monte Carlo {r.get('mc_sigma_db', float('nan')):.3f} dB" if k == "sigma_db" else
               f"Monte Carlo percentile {r.get('mc_p_n_sigma_db', float('nan')):.3f} dB"
               if k == "mean_minus_n_sigma_db" else "closed form")
        _row(res, f"margin {lbl}", r[k], "dB", inp, chk, "stats")
    res.tables.append(("stats", [t("sclink.h.quantity"), t("sclink.h.value_db")],
                       [[t("sclink.s.design"), f"{design:.2f}"], [t("sclink.s.worst"), f"{r['worst_case_db']:.2f}"],
                        [t("sclink.s.rss"), f"{r['rss_adverse_db']:.2f}"], [t("sclink.s.mean"), f"{r['mean_db']:.2f}"],
                        [t("sclink.s.sigma"), f"{r['sigma_db']:.2f}"],
                        [t("sclink.s.mean_n", n=f"{n_sigma:g}"), f"{r['mean_minus_n_sigma_db']:.2f}"]]
                       + ([[t("sclink.s.mc", n=f"{n_sigma:g}"), f"{r['mc_p_n_sigma_db']:.2f}"]] if "mc_p_n_sigma_db" in r else [])))
    chk = case.get("checks") or {}
    _keys(chk, {"criterion"}, "checks")
    if chk.get("criterion", True):
        res.checks.append(Check(t("sclink.chk.criterion", n=f"{n_sigma:g}"), r["mean_minus_n_sigma_db"] >= 0,
                                f"{r['mean_minus_n_sigma_db']:.2f} dB"))
    return res


RUNNERS = {"budget": run_budget, "antenna": run_antenna, "volume": run_volume, "stats": run_stats}


def run_case(path, eosat1_root=None, lang=None) -> CaseResult:
    raw = _read(Path(path))
    schema = str(raw.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema == f"c2o.sclink.{kind}/1":
            return fn(path, eosat1_root, lang)
    raise CaseError(f"{path}: unknown schema {schema!r} (c2o.sclink.budget/1, antenna/1, volume/1, stats/1)")
