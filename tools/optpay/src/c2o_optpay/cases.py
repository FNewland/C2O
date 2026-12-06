"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors at every level):

* ``c2o.optpay.instrument/1``  the instrument (see :mod:`c2o_optpay.instrument`)
* ``c2o.optpay.geometry/1``    GSD, swath, edge samples, altitude sweep, along-track sampling,
                               ground speed with Earth rotation, geolocation, swath ruling
* ``c2o.optpay.radiometry/1``  signal, SNR, aggregation, NEdL, saturation, detector figures
* ``c2o.optpay.mtf/1``         component and system MTF at Nyquist (and other frequencies)
* ``c2o.optpay.datavol/1``     raw and compressed rate and volume against store and downlink
* ``c2o.optpay.budget/1``      all four on one instrument

Every case has ``instrument:`` (a path relative to the case file, or an inline mapping),
optional ``extensions:`` (EOSAT-1 overlay files, schema ``c2o.eosat1_extensions/1``),
``title``, ``note`` and ``checks``. Each number carries the validation status of the method
that produced it (:mod:`c2o_optpay.methods`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import TOOL, __version__
from . import datavol as dv
from . import geometry as geo
from . import methods
from . import mtf as mt
from . import radiometry as rad
from ._core import numbers
from .instrument import Instrument, InstrumentError, from_mapping
from .qty import L_SCALE, QuantityError, parse


class CaseError(ValueError):
    pass


@dataclass
class Check:
    key: str
    kw: dict
    passed: bool
    detail: str


@dataclass
class Row:
    key: str
    kw: dict
    value: Any
    unit: str
    inputs: Any
    check: str
    method: str


@dataclass
class CaseResult:
    kind: str
    title: str
    instrument: str
    data: dict
    rows: list[Row] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    methods: set = field(default_factory=set)
    findings: list[tuple[str, dict]] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def method_status(self) -> dict[str, str]:
        return {m: methods.status(m) for m in sorted(self.methods)}

    def number_rows(self, lang: str | None = None) -> list[numbers.NumberRow]:
        from ._core import i18n
        out = []
        for r in self.rows:
            kind = methods.kind_for(r.method)
            out.append(numbers.NumberRow(
                value=r.value, unit=r.unit, label=i18n.t(r.key, lang, **r.kw), tool=TOOL,
                version=__version__, inputs_sha=numbers.inputs_sha(r.inputs), check=r.check, kind=kind,
                basis="" if kind == "calculated" else i18n.t("optpay.estimate_basis", lang, method=r.method)))
        return out

    def as_dict(self, lang: str | None = None) -> dict:
        from ._core import i18n
        return {"kind": self.kind, "title": self.title, "instrument": self.instrument, "tool": TOOL,
                "version": __version__, "passed": self.passed,
                "checks": [{"name": i18n.t(c.key, lang, **c.kw), "passed": c.passed, "detail": c.detail}
                           for c in self.checks],
                "methods": self.method_status(),
                "findings": [i18n.t(k, lang, **kw) for k, kw in self.findings],
                "result": self.data}

    def merge(self, other: "CaseResult") -> None:
        self.data[other.kind] = other.data
        self.rows += other.rows
        self.checks += other.checks
        self.tables += other.tables
        self.methods |= other.methods
        self.findings += other.findings


# ---------------------------------------------------------------------------- loading
COMMON = {"schema", "title", "note", "instrument", "extensions", "checks"}


def _read(path: Path) -> dict:
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _instrument(case: dict, base: Path, eosat1_root=None) -> Instrument:
    raw = case.get("instrument")
    ext = list(case.get("extensions") or [])
    try:
        if isinstance(raw, str):
            p = (base / raw).resolve()
            doc = _read(p)
            ext_abs = [str((base / e).resolve()) for e in ext]
            return from_mapping(doc, p.parent, eosat1_root, ext_abs)
        if isinstance(raw, dict):
            return from_mapping(raw, base, eosat1_root, ext)
    except InstrumentError as exc:
        raise CaseError(str(exc)) from None
    raise CaseError("give instrument: <path> or an inline instrument mapping")


def _check_keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def _qs(values, dim: str, key: str) -> list[float]:
    try:
        return [parse(v, dim) for v in (values or [])]
    except QuantityError as exc:
        raise CaseError(f"{key}: {exc}") from None


def _q(value, dim: str, key: str) -> float:
    try:
        return parse(value, dim)
    except QuantityError as exc:
        raise CaseError(f"{key}: {exc}") from None


def load(path: str | Path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Instrument]:
    path = Path(path)
    case = _read(path)
    if case.get("schema") != schema:
        raise CaseError(f"{path}: schema is {case.get('schema')!r}, expected {schema!r}")
    _check_keys(case, allowed | COMMON, str(path))
    return case, _instrument(case, path.parent, eosat1_root)


def _row(res: CaseResult, key, value, unit, inputs, check, method, **kw):
    res.rows.append(Row(key, kw, value, unit, inputs, check, method))
    res.methods.add(method)


# ---------------------------------------------------------------------------- geometry
GEOMETRY_KEYS = {"altitudes", "pointing_angles", "latitudes", "swath_ruling"}
GEOMETRY_CHECKS = {"swath_min", "swath_model", "gsd_max", "oversampling_max"}


def geometry_case(case: dict, inst: Instrument) -> CaseResult:
    _check_keys(case.get("checks") or {}, GEOMETRY_CHECKS, "checks")
    res = CaseResult("geometry", case.get("title", "imaging geometry"), inst.name, {})
    p, f, h, re_ = inst.det.pitch_m, inst.focal_m, inst.alt_m, inst.r_earth_m
    ifov, gsd, fov = inst.ifov_rad, inst.gsd_m, inst.fov_rad
    sw_f, sw_s = geo.swath_flat(h, fov), geo.swath_spherical(h, fov, re_)
    edge = geo.view(h, fov / 2, re_)
    cross, along = geo.footprint(h, ifov, fov / 2, re_)
    cross_f, along_f = geo.footprint(h, ifov, fov / 2, None)
    ins = {"alt_m": h, "pitch_m": p, "focal_m": f, "n_px": inst.det.n_px, "r_earth_m": re_}
    res.data["nadir"] = {"altitude_km": h / 1e3, "ifov_urad": ifov * 1e6, "gsd_m": gsd,
                         "fov_deg": math.degrees(fov), "swath_flat_km": sw_f / 1e3,
                         "swath_spherical_km": sw_s / 1e3, "n_times_gsd_km": inst.det.n_px * gsd / 1e3,
                         "edge_slant_range_km": edge.slant_range_m / 1e3,
                         "edge_view_zenith_deg": math.degrees(edge.view_zenith_rad),
                         "edge_cross_m": cross, "edge_along_m": along,
                         "edge_cross_flat_m": cross_f, "edge_along_flat_m": along_f,
                         "earth_radius_km": re_ / 1e3}
    _row(res, "optpay.row.ifov", ifov * 1e6, "urad", ins, "p/f", "geometry.nadir")
    _row(res, "optpay.row.gsd", gsd, "m", ins, f"N x GSD = {inst.det.n_px * gsd / 1e3:.3f} km = flat swath",
         "geometry.nadir")
    _row(res, "optpay.row.fov", math.degrees(fov), "deg", ins, "2 atan(Np/2f)", "geometry.nadir")
    _row(res, "optpay.row.swath_flat", sw_f / 1e3, "km", ins,
         f"spherical {sw_s / 1e3:.1f} km ({100 * (sw_s / sw_f - 1):+.2f} %)", "geometry.nadir")
    _row(res, "optpay.row.swath_sph", sw_s / 1e3, "km", ins,
         f"slant range at edge {edge.slant_range_m / 1e3:.1f} km by law of sines", "geometry.spherical")
    _row(res, "optpay.row.edge_cross", cross, "m", ins, f"flat Earth {cross_f:.1f} m", "geometry.spherical")
    _row(res, "optpay.row.edge_along", along, "m", ins, f"flat Earth {along_f:.1f} m", "geometry.spherical")
    # altitude sweep
    alts = _qs(case.get("altitudes"), "length", "altitudes")
    if alts:
        tab = geo.table_vs_altitude(alts, inst.det.n_px, p, f, re_)
        res.data["vs_altitude"] = [
            {"altitude_km": r["alt_m"] / 1e3, "gsd_m": r["gsd_m"], "swath_flat_km": r["swath_flat_m"] / 1e3,
             "swath_spherical_km": r["swath_spherical_m"] / 1e3, "edge_cross_m": r["edge_cross_m"],
             "edge_along_m": r["edge_along_m"], "edge_cross_flat_m": r["edge_cross_flat_m"],
             "edge_along_flat_m": r["edge_along_flat_m"], "edge_slant_range_km": r["edge_slant_range_m"] / 1e3,
             "edge_view_zenith_deg": math.degrees(r["edge_view_zenith_rad"])} for r in tab]
        res.tables.append(("optpay.table.vs_altitude",
                           ["optpay.col.alt_km", "optpay.col.gsd_m", "optpay.col.swath_flat_km",
                            "optpay.col.swath_sph_km", "optpay.col.edge_cross_m", "optpay.col.edge_along_m"],
                           [[f"{r['alt_m'] / 1e3:.0f}", f"{r['gsd_m']:.2f}", f"{r['swath_flat_m'] / 1e3:.1f}",
                             f"{r['swath_spherical_m'] / 1e3:.1f}", f"{r['edge_cross_m']:.1f}",
                             f"{r['edge_along_m']:.1f}"] for r in tab]))
        res.methods.add("geometry.spherical")
    # along-track sampling
    vg = inst.v_ground
    matched = inst.matched_line_rate_hz
    at = {"v_ground_km_s": vg / 1e3, "line_rate_matched_hz": matched, "dwell_matched_ms": 1e3 / matched,
          "integration_time_ms": inst.t_int_s * 1e3, "smear_px": inst.smear_px}
    if math.isfinite(inst.line_rate_hz):
        lr = inst.line_rate_hz
        at.update({"line_rate_hz": lr, "line_period_ms": 1e3 / lr, "oversampling": lr / matched,
                   "along_spacing_m": geo.along_track_spacing(vg, lr)})
        if inst.lines_per_frame:
            at["strip_km"] = geo.strip_length(inst.lines_per_frame, lr, vg) / 1e3
            at["lines_per_frame"] = inst.lines_per_frame
    res.data["along_track"] = at
    lins = {**ins, "line_rate_hz": inst.line_rate_hz, "t_int_s": inst.t_int_s}
    _row(res, "optpay.row.v_ground", vg / 1e3, "km/s", ins,
         f"2 pi R / v_g = {2 * math.pi * re_ / vg:.1f} s = orbit period", "geometry.line_rate")
    _row(res, "optpay.row.line_matched", matched, "Hz", lins, f"dwell {1e3 / matched:.3f} ms", "geometry.line_rate")
    if "oversampling" in at:
        _row(res, "optpay.row.oversampling", at["oversampling"], "-", lins,
             f"along-track spacing {at['along_spacing_m']:.2f} m vs GSD {gsd:.2f} m", "geometry.line_rate")
    if math.isfinite(inst.t_int_s):
        _row(res, "optpay.row.smear", inst.smear_px, "px", lins,
             f"t_int {inst.t_int_s * 1e3:.3f} ms x matched rate {matched:.1f} Hz", "geometry.line_rate")
    if "strip_km" in at:
        _row(res, "optpay.row.strip", at["strip_km"], "km", lins,
             f"{inst.lines_per_frame} lines / {inst.line_rate_hz:g} Hz x v_g", "geometry.line_rate")
    lats = _qs(case.get("latitudes"), "angle", "latitudes")
    if lats:
        if inst.inc_rad is None:
            raise CaseError("latitudes: give orbit.inclination in the instrument")
        rows = []
        for lat in lats:
            v = geo.ground_speed_rotating(h, inst.inc_rad, lat, re_)
            rows.append({"lat_deg": math.degrees(lat), "v_ground_km_s": v / 1e3,
                         "line_rate_matched_hz": v / gsd, "change_pct": 100 * (v / vg - 1)})
        res.data["ground_speed_rotating"] = rows
        res.tables.append(("optpay.table.rotation",
                           ["optpay.col.lat_deg", "optpay.col.v_ground", "optpay.col.line_matched", "optpay.col.change_pct"],
                           [[f"{r['lat_deg']:.1f}", f"{r['v_ground_km_s']:.4f}", f"{r['line_rate_matched_hz']:.1f}",
                             f"{r['change_pct']:+.2f}"] for r in rows]))
    # geolocation
    angles = list(_qs(case.get("pointing_angles"), "angle", "pointing_angles"))
    if inst.pointing_error_rad is not None:
        angles = [inst.pointing_error_rad] + angles
    if angles:
        rows = []
        for a in angles:
            g = geo.geolocation_error(h, a)
            rows.append({"angle_deg": math.degrees(a), "ground_m": g, "in_gsd": g / gsd, "in_ifov": a / ifov,
                         "small_angle_m": geo.geolocation_error(h, a, small_angle=True)})
        res.data["geolocation"] = rows
        res.tables.append(("optpay.table.geolocation",
                           ["optpay.col.angle_deg", "optpay.col.ground_m", "optpay.col.in_gsd", "optpay.col.in_ifov"],
                           [[f"{r['angle_deg']:g}", f"{r['ground_m']:.1f}", f"{r['in_gsd']:.2f}", f"{r['in_ifov']:.2f}"]
                            for r in rows]))
        if inst.pointing_error_rad is not None:
            r0 = rows[0]
            _row(res, "optpay.row.geolocation", r0["ground_m"], "m", {"alt_m": h, "angle": inst.pointing_error_rad},
                 f"small angle {r0['small_angle_m']:.1f} m; {r0['in_gsd']:.2f} GSD = {r0['in_ifov']:.2f} IFOV",
                 "geometry.geolocation")
    # swath ruling (e.g. EOSAT-1's 240 km owner ruling made at 450 km)
    rul = case.get("swath_ruling")
    if rul:
        _check_keys(rul, {"swath", "altitude", "note"}, "swath_ruling")
        sw = _q(rul["swath"], "length", "swath_ruling.swath")
        h_r = _q(rul["altitude"], "length", "swath_ruling.altitude") if "altitude" in rul else None
        fov_need = geo.fov_for_swath(sw, h, None)
        fov_need_s = geo.fov_for_swath(sw, h, re_)
        f_need = geo.focal_for_fov(inst.det.n_px, p, fov_need)
        d = {"ruling_swath_km": sw / 1e3, "geometry_swath_flat_km": sw_f / 1e3,
             "difference_km": (sw_f - sw) / 1e3, "difference_pct": 100 * (sw_f / sw - 1),
             "fov_for_ruling_flat_deg": math.degrees(fov_need), "fov_for_ruling_spherical_deg": math.degrees(fov_need_s),
             "focal_for_ruling_mm": f_need * 1e3, "gsd_at_that_focal_m": geo.gsd_nadir(h, p, f_need),
             "line_rate_matched_at_that_focal_hz": vg / geo.gsd_nadir(h, p, f_need)}
        if h_r is not None:
            d["ruling_altitude_km"] = h_r / 1e3
            d["geometry_swath_at_ruling_altitude_km"] = geo.swath_flat(h_r, fov) / 1e3
            d["gsd_at_ruling_altitude_m"] = geo.gsd_nadir(h_r, p, f)
            d["line_rate_matched_at_ruling_altitude_hz"] = geo.matched_line_rate(
                geo.ground_speed(h_r, re_), geo.gsd_nadir(h_r, p, f))
        res.data["swath_ruling"] = d
        if abs(d["difference_pct"]) > 1.0:
            res.findings.append(("optpay.finding.swath_ruling",
                                 {"ruling": f"{sw / 1e3:.0f}", "alt": f"{h / 1e3:.0f}", "swath": f"{sw_f / 1e3:.1f}",
                                  "fov": f"{d['fov_for_ruling_flat_deg']:.3f}", "focal": f"{d['focal_for_ruling_mm']:.1f}",
                                  "gsd": f"{d['gsd_at_that_focal_m']:.1f}"}))
    # checks
    chk = case.get("checks") or {}
    model = chk.get("swath_model", "flat")
    sw_c = sw_f if model == "flat" else sw_s
    if "swath_min" in chk:
        lim = _q(chk["swath_min"], "length", "checks.swath_min")
        if model not in ("flat", "spherical"):
            raise CaseError("checks.swath_model: flat or spherical")
        res.checks.append(Check(f"optpay.check.swath_min_{model}", {}, sw_c >= lim,
                                f"{sw_c / 1e3:.1f} km >= {lim / 1e3:.1f} km"))
    if "gsd_max" in chk:
        lim = _q(chk["gsd_max"], "length", "checks.gsd_max")
        res.checks.append(Check("optpay.check.gsd_max", {}, gsd <= lim, f"{gsd:.2f} m <= {lim:.2f} m"))
    if "oversampling_max" in chk and "oversampling" in at:
        lim = float(chk["oversampling_max"])
        res.checks.append(Check("optpay.check.oversampling_max", {}, at["oversampling"] <= lim,
                                f"{at['oversampling']:.3f} <= {lim:g}"))
    res.tables.insert(0, ("optpay.table.geometry", ["optpay.col.quantity", "optpay.col.value", "optpay.col.unit"], [
        ["optpay.q.ifov", f"{ifov * 1e6:.2f}", "urad"], ["optpay.q.gsd", f"{gsd:.2f}", "m"],
        ["optpay.q.fov", f"{math.degrees(fov):.3f}", "deg"], ["optpay.q.swath_flat", f"{sw_f / 1e3:.1f}", "km"],
        ["optpay.q.swath_sph", f"{sw_s / 1e3:.1f}", "km"],
        ["optpay.q.edge_sample", f"{cross:.1f} / {along:.1f}", "m"],
        ["optpay.q.v_ground", f"{vg / 1e3:.4f}", "km/s"], ["optpay.q.line_matched", f"{matched:.1f}", "Hz"],
        ["optpay.q.line_rate", f"{inst.line_rate_hz:g}", "Hz"],
        ["optpay.q.oversampling", f"{at.get('oversampling', float('nan')):.3f}", "-"],
        ["optpay.q.smear", f"{inst.smear_px:.3f}", "px"]]))
    return res


# ---------------------------------------------------------------------------- radiometry
RADIOMETRY_KEYS = {"levels", "route", "integration_times", "aggregate_cells", "spectral_check"}
RADIOMETRY_CHECKS = {"snr_spec", "no_saturation", "snr_min_full"}


def radiometry_case(case: dict, inst: Instrument) -> CaseResult:
    _check_keys(case.get("checks") or {}, RADIOMETRY_CHECKS, "checks")
    if not inst.bands:
        raise CaseError("radiometry needs bands")
    if not math.isfinite(inst.f_number):
        raise CaseError("radiometry needs optics.f_number")
    if not math.isfinite(inst.t_int_s):
        raise CaseError("radiometry needs operations.line_rate or operations.integration_time")
    route = case.get("route", "etendue")
    if route not in ("etendue", "paraxial", "cone", "spectral"):
        raise CaseError(f"route: unknown {route!r}")
    det, t = inst.det, inst.t_int_s
    cells = _qs(case.get("aggregate_cells", ["300 m", "1 km"]), "length", "aggregate_cells")
    t_extra = _qs(case.get("integration_times"), "time", "integration_times")
    res = CaseResult("radiometry", case.get("title", "radiometry and SNR"), inst.name, {})
    res.methods |= {"radiometry.camera_equation", "radiometry.snr", "radiometry.photons"}
    gsd = inst.gsd_m
    res.data["detector"] = {"gain_e_per_dn": det.gain, "quant_noise_e": det.quant_noise_e,
                            "threshold_e": rad.threshold_electrons(det, t),
                            "snr_max": rad.snr_max(det, t) if math.isfinite(det.full_well_e) else None,
                            "snr_max_db": rad.to_db20(rad.snr_max(det, t)) if math.isfinite(det.full_well_e) else None,
                            "dynamic_range_db": rad.to_db20(rad.dynamic_range(det, t)) if math.isfinite(det.full_well_e) else None,
                            "integration_time_ms": t * 1e3, "f_number": inst.f_number,
                            "aperture_mm": inst.focal_m / inst.f_number * 1e3,
                            "etendue_m2sr": rad.etendue_pixel(inst.focal_m, inst.f_number, det.pitch_m),
                            "n_aggregate": {f"{c:g}": rad.n_aggregate(c, gsd) for c in cells}}
    levels_req = case.get("levels")
    table, bands_out = [], {}
    chk = case.get("checks") or {}
    for b in inst.bands:
        kw = dict(focal_m=inst.focal_m)
        s_per_l = rad.signal_electrons(1.0, b, inst.f_number, det, t, route=route, **kw)  # e- per SI radiance
        bo = {"centre_nm": b.centre_m * 1e9, "width_nm": b.width_m * 1e9, "transmittance": b.transmittance,
              "qe": b.qe, "responsivity_e_per_L": s_per_l * L_SCALE, "levels": {}}
        if math.isfinite(det.full_well_e):
            lsat = rad.saturation_radiance(s_per_l, det)
            bo["saturation_radiance"] = lsat / L_SCALE
        levels = levels_req or list(b.radiance)
        for lvl in levels:
            if lvl not in b.radiance:
                raise CaseError(f"band {b.name}: no radiance level {lvl!r}")
            L = b.radiance[lvl]
            S = rad.signal_electrons(L, b, inst.f_number, det, t, route=route, **kw)
            S_cone = rad.signal_electrons(L, b, inst.f_number, det, t, route="cone")
            S_par = rad.signal_electrons(L, b, inst.f_number, det, t, route="paraxial")
            S_spec = rad.signal_electrons(L, b, inst.f_number, det, t, route="spectral")
            snr = rad.snr(S, det, t)
            d = {"radiance": L / L_SCALE, "signal_e": S, "signal_cone_e": S_cone, "cone_ratio": S_cone / S_par,
                 "signal_spectral_e": S_spec, "snr_full": snr, "shot_limit": math.sqrt(S),
                 "noise": rad.noise_terms(S, det, t), "nedl": rad.nedl(L, snr) / L_SCALE,
                 "snr_aggregate": {f"{c:g}": rad.snr_aggregate(snr, rad.n_aggregate(c, gsd)) for c in cells},
                 "nedl_aggregate": {f"{c:g}": rad.nedl(L, rad.snr_aggregate(snr, rad.n_aggregate(c, gsd))) / L_SCALE
                                    for c in cells}}
            if math.isfinite(det.full_well_e):
                d["well_fill"] = S / det.full_well_e
            for te in t_extra:
                Se = rad.signal_electrons(L, b, inst.f_number, det, te, route=route, **kw)
                se = rad.snr(Se, det, te)
                d.setdefault("other_times", {})[f"{te * 1e3:g} ms"] = {
                    "signal_e": Se, "snr_full": se,
                    "snr_aggregate": {f"{c:g}": rad.snr_aggregate(se, rad.n_aggregate(c, gsd)) for c in cells}}
            bo["levels"][lvl] = d
            band_in = {"band": b.name, "L": L, "tau": b.transmittance, "qe": b.qe, "N": inst.f_number,
                       "p": det.pitch_m, "f": inst.focal_m, "t": t, "route": route}
            _row(res, "optpay.row.signal", S, "e-", band_in,
                 f"spectral integral {S_spec:.0f}; exact cone {S_cone:.0f} (x{S_cone / S_par:.4f})",
                 "radiometry.camera_equation", band=b.name, level=lvl)
            _row(res, "optpay.row.snr", snr, "-", {**band_in, "rn": det.read_noise_e, "fw": det.full_well_e,
                                                    "dark": det.dark_e_per_s, "bits": det.bits},
                 f"shot limit sqrt(S) = {math.sqrt(S):.1f}", "radiometry.snr", band=b.name, level=lvl)
            for c in cells:
                _row(res, "optpay.row.snr_agg", d["snr_aggregate"][f"{c:g}"], "-", {**band_in, "cell": c},
                     f"SNR x sqrt(({c:g} m / {gsd:.2f} m)^2) [uncorrelated noise]", "radiometry.snr",
                     band=b.name, level=lvl, cell=f"{c:g}")
            row = [b.name, lvl, f"{L / L_SCALE:.3g}", f"{S:.0f}", f"{snr:.1f}"]
            row += [f"{d['snr_aggregate'][f'{c:g}']:.0f}" for c in cells]
            row += [f"{d['nedl']:.3g}", f"{d.get('well_fill', float('nan')):.2f}"]
            table.append(row)
        # checks
        if chk.get("snr_spec") and b.snr_spec is not None:
            L = b.radiance.get(b.snr_spec_level)
            if L is None:
                raise CaseError(f"band {b.name}: snr_spec level {b.snr_spec_level!r} has no radiance")
            snr = rad.snr(rad.signal_electrons(L, b, inst.f_number, det, t, route=route, **kw), det, t)
            n = rad.n_aggregate(b.snr_spec_cell_m, gsd) if b.snr_spec_cell_m else 1.0
            val = rad.snr_aggregate(snr, n)
            bo["snr_spec"] = {"value": b.snr_spec, "cell_m": b.snr_spec_cell_m, "achieved": val,
                              "margin": val / b.snr_spec, "side_for_spec_m": gsd * b.snr_spec / snr}
            res.checks.append(Check("optpay.check.snr_spec", {"band": b.name}, val >= b.snr_spec,
                                    f"{val:.0f} >= {b.snr_spec:g} at {(b.snr_spec_cell_m or gsd):g} m "
                                    f"(full resolution {snr:.1f})"))
        for lvl in chk.get("no_saturation") or []:
            if lvl in b.radiance and math.isfinite(det.full_well_e):
                fill = rad.signal_electrons(b.radiance[lvl], b, inst.f_number, det, t, route=route, **kw) / det.full_well_e
                t90 = rad.integration_for_fill(0.9, b.radiance[lvl], s_per_l / t, det)
                bo.setdefault("saturation", {})[lvl] = {"fill": fill, "t_for_90pct_ms": t90 * 1e3}
                res.checks.append(Check("optpay.check.no_saturation", {"band": b.name, "level": lvl}, fill <= 1.0,
                                        f"well fill {fill:.2f} at {t * 1e3:.3f} ms; 90 % fill needs "
                                        f"{t90 * 1e3:.3f} ms"))
        if "snr_min_full" in chk:
            lvl = b.snr_spec_level
            snr = rad.snr(rad.signal_electrons(b.radiance[lvl], b, inst.f_number, det, t, route=route, **kw), det, t)
            lim = float(chk["snr_min_full"])
            res.checks.append(Check("optpay.check.snr_min_full", {"band": b.name}, snr >= lim, f"{snr:.1f} >= {lim:g}"))
        bands_out[b.name] = bo
    res.data["bands"] = bands_out
    res.data["route"] = route
    head = ["optpay.col.band", "optpay.col.level", "optpay.col.radiance", "optpay.col.signal", "optpay.col.snr_full"]
    head += [("optpay.col.snr_agg", {"cell": f"{c:g}"}) for c in cells] + ["optpay.col.nedl", "optpay.col.fill"]
    res.tables.append(("optpay.table.radiometry", head, table))
    return res


# ---------------------------------------------------------------------------- MTF
MTF_KEYS = {"frequencies_px", "integration_times", "numeric_check", "curve_points"}
MTF_CHECKS = {"across_min", "along_min"}


def mtf_case(case: dict, inst: Instrument) -> CaseResult:
    _check_keys(case.get("checks") or {}, MTF_CHECKS, "checks")
    if not inst.bands or not math.isfinite(inst.f_number):
        raise CaseError("mtf needs bands and optics.f_number")
    res = CaseResult("mtf", case.get("title", "MTF budget"), inst.name, {})
    res.methods |= {"mtf.diffraction", "mtf.detector", "mtf.smear", "mtf.jitter", "mtf.system"}
    p = inst.det.pitch_m
    freqs = [float(x) for x in case.get("frequencies_px", [0.5])]
    numeric = case.get("numeric_check", True)
    t_extra = _qs(case.get("integration_times"), "time", "integration_times")
    smear_px = inst.smear_px
    res.data["common"] = {"nyquist_cy_mm": mt.nyquist(p) / 1e3, "detector_nyquist": mt.detector(0.5, inst.det.fill_factor),
                          "smear_px": smear_px, "smear_nyquist": mt.smear(0.5, smear_px),
                          "jitter_px": inst.jitter_px, "jitter_urad": inst.jitter_px * inst.ifov_rad * 1e6,
                          "jitter_nyquist": mt.jitter(0.5, inst.jitter_px),
                          "sine_jitter_px": inst.sine_jitter_px,
                          "aberration_nyquist": inst.aberration_nyq}
    table, out = [], {}
    chk = case.get("checks") or {}
    for b in inst.bands:
        wl = b.centre_m
        bo = {"cutoff_cy_mm": mt.cutoff(wl, inst.f_number) / 1e3, "Q": wl * inst.f_number / p,
              "airy_diameter_um": mt.airy_diameter(wl, inst.f_number) * 1e6,
              "depth_of_focus_pm_um": 2 * wl * inst.f_number ** 2 * 1e6, "at": {}}
        for nu in freqs:
            comp = mt.system(nu, wl, inst.f_number, p, smear_px=smear_px, jitter_px=inst.jitter_px,
                             aberration_nyq=inst.aberration_nyq, fill_factor=inst.det.fill_factor,
                             sine_jitter_px=inst.sine_jitter_px)
            comp = {k: float(v) for k, v in comp.items()}
            if numeric:
                comp["diffraction_numeric"] = mt.diffraction_numeric(nu / p, wl, inst.f_number)
            for te in t_extra:
                sm = geo.smear_pixels(te, inst.v_ground, inst.gsd_m)
                comp[f"along_at_{te * 1e3:g}ms"] = comp["across"] * mt.smear(nu, sm)
            bo["at"][f"{nu:g}"] = comp
            table.append([b.name, f"{nu:g}", f"{comp['diffraction']:.4f}",
                          f"{comp.get('diffraction_numeric', float('nan')):.4f}", f"{comp['detector']:.3f}",
                          f"{comp['smear']:.3f}", f"{comp['jitter'] * comp['jitter_sine']:.3f}",
                          f"{comp['aberration']:.3f}", f"{comp['across']:.3f}", f"{comp['along']:.3f}"])
        nyq = bo["at"].get("0.5") or mt.system(0.5, wl, inst.f_number, p, smear_px=smear_px,
                                                 jitter_px=inst.jitter_px, aberration_nyq=inst.aberration_nyq,
                                                 fill_factor=inst.det.fill_factor)
        ins = {"band": b.name, "N": inst.f_number, "p": p, "smear": smear_px, "jitter": inst.jitter_px,
               "aberr": inst.aberration_nyq}
        dn = nyq.get("diffraction_numeric")
        _row(res, "optpay.row.mtf_diff", float(nyq["diffraction"]), "-", ins,
             f"numerical pupil autocorrelation {dn:.4f}" if dn is not None else "closed form",
             "mtf.diffraction", band=b.name)
        _row(res, "optpay.row.mtf_across", float(nyq["across"]), "-", ins,
             "product of component MTFs", "mtf.system", band=b.name)
        _row(res, "optpay.row.mtf_along", float(nyq["along"]), "-", ins,
             f"across x smear sinc({smear_px:.3f} x 0.5)", "mtf.system", band=b.name)
        if "across_min" in chk:
            lim = float(chk["across_min"])
            res.checks.append(Check("optpay.check.mtf_across", {"band": b.name}, nyq["across"] >= lim,
                                    f"{float(nyq['across']):.3f} >= {lim:g}"))
        if "along_min" in chk:
            lim = float(chk["along_min"])
            res.checks.append(Check("optpay.check.mtf_along", {"band": b.name}, nyq["along"] >= lim,
                                    f"{float(nyq['along']):.3f} >= {lim:g}"))
        n_curve = int(case.get("curve_points", 0) or 0)
        if n_curve:
            import numpy as np
            nu = np.linspace(0.0, 0.5, n_curve)
            c = mt.system(nu, wl, inst.f_number, p, smear_px=smear_px, jitter_px=inst.jitter_px,
                          aberration_nyq=inst.aberration_nyq, fill_factor=inst.det.fill_factor,
                          sine_jitter_px=inst.sine_jitter_px)
            bo["curve"] = {"nu_px": nu.tolist(), "across": c["across"].tolist(), "along": c["along"].tolist()}
        out[b.name] = bo
    res.data["bands"] = out
    res.tables.append(("optpay.table.mtf",
                       ["optpay.col.band", "optpay.col.nu_px", "optpay.col.diffraction", "optpay.col.numeric",
                        "optpay.col.detector", "optpay.col.smear", "optpay.col.jitter", "optpay.col.aberration",
                        "optpay.col.across", "optpay.col.along"], table))
    return res


# ---------------------------------------------------------------------------- data volume
DATAVOL_KEYS = {"frames_per_day", "imaging_time_per_day", "line_rate_matched"}
DATAVOL_CHECKS = {"downlink_closes", "storage_days_min"}


def datavol_case(case: dict, inst: Instrument) -> CaseResult:
    _check_keys(case.get("checks") or {}, DATAVOL_CHECKS, "checks")
    res = CaseResult("datavol", case.get("title", "data rate and volume"), inst.name, {})
    res.methods.add("datavol.raw")
    det, nb = inst.det, max(inst.n_bands, 1)
    d = inst.data
    lr = inst.line_rate_hz
    bpl = dv.bits_per_line(det.n_px, nb, det.bits)
    out = {"bytes_per_line": bpl / 8, "n_bands": nb}
    ins = {"n_px": det.n_px, "bands": nb, "bits": det.bits, "line_rate": lr}
    if math.isfinite(lr):
        raw = dv.raw_rate(det.n_px, nb, det.bits, lr)
        out["raw_rate_mbps"] = raw / 1e6
        _row(res, "optpay.row.raw_rate", raw / 1e6, "Mbit/s", ins, f"{det.n_px} x {nb} x {det.bits} bit x {lr:g} Hz",
             "datavol.raw")
    else:
        raw = None
    mraw = dv.raw_rate(det.n_px, nb, det.bits, inst.matched_line_rate_hz)
    out["raw_rate_matched_mbps"] = mraw / 1e6
    _row(res, "optpay.row.raw_rate_matched", mraw / 1e6, "Mbit/s", {**ins, "matched": inst.matched_line_rate_hz},
         f"at {inst.matched_line_rate_hz:.1f} Hz", "datavol.raw")
    frame = None
    if inst.lines_per_frame:
        frame = dv.frame_bits(det.n_px, nb, det.bits, inst.lines_per_frame)
        out["frame_MB"] = frame / 8e6
        out["lines_per_frame"] = inst.lines_per_frame
        _row(res, "optpay.row.frame", frame / 8e6, "MB", {**ins, "lines": inst.lines_per_frame},
             "1 MB = 1e6 bytes", "datavol.raw")
        if raw:
            out["frame_readout_s"] = dv.readout_time(frame, raw)
    img = d.get("image_size")
    rate, eff = d.get("downlink_rate"), d.get("downlink_efficiency", 1.0)
    ratio = d.get("compression_ratio")
    if img:
        out["image_MB"] = img / 8e6
        out["image_lines"] = dv.lines_in(img, det.n_px, nb, det.bits)
        out["image_strip_km"] = out["image_lines"] / lr * inst.v_ground / 1e3 if math.isfinite(lr) else None
        if raw:
            out["image_readout_s"] = dv.readout_time(img, raw)
        if frame:
            out["frame_to_image"] = frame / img
    if rate:
        out["downlink_rate_bps"] = rate
        out["downlink_efficiency"] = eff
        if frame:
            t = dv.downlink_time(frame, rate, eff)
            out["frame_downlink_s"] = t
            _row(res, "optpay.row.frame_dump", t, "s", {"frame": frame, "rate": rate, "eff": eff},
                 f"{t / 3600:.2f} h", "datavol.raw")
        if img:
            t = dv.downlink_time(img, rate, eff)
            out["image_downlink_s"] = t
            _row(res, "optpay.row.image_dump", t, "s", {"image": img, "rate": rate, "eff": eff},
                 f"{img / 8:.0f} bytes / ({rate:g} bit/s x {eff:g} / 8)", "datavol.raw")
    store = d.get("storage")
    if store:
        out["storage_MB"] = store / 8e6
        if frame:
            out["raw_frames_in_store"] = dv.items_in_store(store, frame)
        if img:
            out["images_in_store"] = dv.items_in_store(store, img)
    if ratio:
        res.methods.add("datavol.compressed")
        out["compression_ratio"] = ratio
        if frame:
            out["frame_compressed_MB"] = dv.compressed(frame, ratio) / 8e6
            if rate:
                out["frame_compressed_downlink_s"] = dv.downlink_time(dv.compressed(frame, ratio), rate, eff)
            if store:
                out["compressed_frames_in_store"] = dv.items_in_store(store, dv.compressed(frame, ratio))
    contact = d.get("contact_per_day")
    cap = None
    if contact and rate:
        cap = dv.daily_capacity(contact, rate, eff)
        out["capacity_MB_per_day"] = cap / 8e6
        _row(res, "optpay.row.capacity", cap / 8e6, "MB/day", {"contact": contact, "rate": rate, "eff": eff},
             f"{contact / 3600:g} h x {rate:g} bit/s x {eff:g}", "datavol.raw")
    gen = None
    if "frames_per_day" in case and frame:
        gen = float(case["frames_per_day"]) * frame
    elif "imaging_time_per_day" in case and raw:
        gen = _q(case["imaging_time_per_day"], "time", "imaging_time_per_day") * raw
    if gen is not None:
        out["generated_raw_MB_per_day"] = gen / 8e6
        gen_c = dv.compressed(gen, ratio) if ratio else gen
        out["generated_stored_MB_per_day"] = gen_c / 8e6
        if store:
            out["days_to_fill_no_downlink"] = dv.days_to_fill(store, gen_c)
            out["days_to_fill_with_downlink"] = dv.days_to_fill(store, gen_c, cap or 0.0)
        if cap:
            out["downlink_margin_pct"] = 100 * (cap / gen_c - 1)
        _row(res, "optpay.row.generated", gen_c / 8e6, "MB/day", {"gen": gen, "ratio": ratio},
             f"raw {gen / 8e6:.1f} MB/day / ratio {ratio or 1:g}", "datavol.compressed" if ratio else "datavol.raw")
    chk = case.get("checks") or {}
    if chk.get("downlink_closes"):
        if gen is None or cap is None:
            raise CaseError("checks.downlink_closes needs frames_per_day (or imaging_time_per_day), "
                            "data.contact_per_day and data.downlink_rate")
        gen_c = out["generated_stored_MB_per_day"] * 8e6
        res.checks.append(Check("optpay.check.downlink", {}, gen_c <= cap,
                                f"{gen_c / 8e6:.1f} MB/day generated vs {cap / 8e6:.1f} MB/day downlink"))
    if "storage_days_min" in chk:
        days = out.get("days_to_fill_with_downlink")
        if days is None:
            raise CaseError("checks.storage_days_min needs data.storage and a daily volume")
        lim = _q(chk["storage_days_min"], "time", "checks.storage_days_min") / 86400
        res.checks.append(Check("optpay.check.storage", {}, days >= lim, f"{days:.1f} d >= {lim:g} d"))
    res.data.update(out)
    res.tables.append(("optpay.table.datavol", ["optpay.col.quantity", "optpay.col.value"],
                       [[f"optpay.dv.{k}", f"{v:.6g}" if isinstance(v, float) else str(v)] for k, v in out.items()]))
    return res


# ---------------------------------------------------------------------------- runners
SCHEMAS = {"geometry": GEOMETRY_KEYS, "radiometry": RADIOMETRY_KEYS, "mtf": MTF_KEYS, "datavol": DATAVOL_KEYS}
FUNCS = {"geometry": geometry_case, "radiometry": radiometry_case, "mtf": mtf_case, "datavol": datavol_case}
CHECKS = {"geometry": GEOMETRY_CHECKS, "radiometry": RADIOMETRY_CHECKS, "mtf": MTF_CHECKS, "datavol": DATAVOL_CHECKS}


def _runner(kind: str):
    def run(path: str | Path, eosat1_root=None) -> CaseResult:
        case, inst = load(path, f"c2o.optpay.{kind}/1", SCHEMAS[kind], eosat1_root)
        return FUNCS[kind](case, inst)
    run.__name__ = f"run_{kind}"
    run.__doc__ = f"Run a ``c2o.optpay.{kind}/1`` case file."
    return run


run_geometry = _runner("geometry")
run_radiometry = _runner("radiometry")
run_mtf = _runner("mtf")
run_datavol = _runner("datavol")


def run_budget(path: str | Path, eosat1_root=None) -> CaseResult:
    """Run a ``c2o.optpay.budget/1`` case: sections geometry, radiometry, mtf, datavol, each a
    mapping of that case's keys plus its own ``checks``."""
    case, inst = load(path, "c2o.optpay.budget/1", set(SCHEMAS), eosat1_root)
    if case.get("checks"):
        raise CaseError("budget: put checks inside each section")
    res = CaseResult("budget", case.get("title", "optical payload budget"), inst.name, {})
    for kind in SCHEMAS:
        if kind not in case:
            continue
        sec = case[kind] or {}
        _check_keys(sec, SCHEMAS[kind] | {"checks"}, kind)
        res.merge(FUNCS[kind](sec, inst))
    return res


RUNNERS = {"geometry": run_geometry, "radiometry": run_radiometry, "mtf": run_mtf, "datavol": run_datavol,
           "budget": run_budget}


def run_case(path: str | Path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.optpay.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not an optpay case")
