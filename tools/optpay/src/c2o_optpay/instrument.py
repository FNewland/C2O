"""The instrument description (schema ``c2o.optpay.instrument/1``) shared by every case.

An instrument file (or an ``instrument:`` mapping inside a case file) has these sections;
unknown keys are errors at every level (TOOL_MAP principle 3). Dimensional values are
strings with units (``"513 km"``, ``"70.2 W/m2/um/sr"``) or EOSAT-1 references
``{eosat1: "subsystems/payload.yaml:focal_length_mm"}`` / ``{eosat1: "p1.optics.f_number"}``
(an extension key from an overlay listed under ``extensions:``). Bare numbers are refused
for dimensional values.

    orbit:      altitude, earth_radius ("6371 km" if absent), inclination, mu (m3/s2 number)
    optics:     focal_length, f_number, aberration_mtf_nyquist (allocation, default 1)
    detector:   pixels_across, pitch, bits, read_noise_e, full_well_e, dark_e_per_s,
                gain_e_per_dn, fill_factor
    bands:      [{name, centre, width, transmittance, qe, radiance: {level: L, ...},
                  snr_spec: {value, cell, level}, spectral: {wavelength: [..], radiance: [..],
                  transmittance: [..], qe: [..]}}]
    operations: line_rate, integration_time ("line" = one line period, or a time),
                lines_per_frame
    pointing:   jitter_px_rms or jitter_rms (angle), sine_jitter_px, pointing_error (angle)
    data:       storage, downlink_rate, downlink_efficiency, contact_per_day,
                compression_ratio, image_size
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import geometry as geo
from .qty import QuantityError, parse
from .radiometry import Band, Detector

SCHEMA = "c2o.optpay.instrument/1"

SECTIONS = {
    "orbit": {"altitude": "length", "earth_radius": "length", "inclination": "angle",
              "mu": "dimensionless"},
    "optics": {"focal_length": "length", "f_number": "dimensionless",
               "aberration_mtf_nyquist": "dimensionless"},
    "detector": {"pixels_across": "int", "pitch": "length", "bits": "int",
                 "read_noise_e": "dimensionless", "full_well_e": "dimensionless",
                 "dark_e_per_s": "dimensionless", "gain_e_per_dn": "dimensionless",
                 "fill_factor": "dimensionless"},
    "operations": {"line_rate": "frequency", "integration_time": "time", "lines_per_frame": "int"},
    "pointing": {"jitter_px_rms": "dimensionless", "jitter_rms": "angle",
                 "sine_jitter_px": "dimensionless", "pointing_error": "angle"},
    "data": {"storage": "data", "downlink_rate": "data_rate", "downlink_efficiency": "dimensionless",
             "contact_per_day": "time", "compression_ratio": "dimensionless", "image_size": "data"},
}
BAND_KEYS = {"name", "centre", "width", "transmittance", "qe", "radiance", "snr_spec", "spectral"}
TOP_KEYS = {"schema", "name", "extensions", "bands", "note", *SECTIONS}


class InstrumentError(ValueError):
    pass


class _Resolver:
    """Turns raw YAML values into SI floats, resolving EOSAT-1 references on demand."""

    def __init__(self, base: Path, extensions: list[str], eosat1_root=None):
        self.base = base
        self.ext_paths = [(base / e).resolve() for e in extensions]
        self.root = eosat1_root
        self._cfg = None
        self.provenance: dict[str, str] = {}
        self.extension_keys: set[str] = set()

    @property
    def cfg(self):
        if self._cfg is None:
            from c2o_core import eosat1
            self._cfg = eosat1.load(self.root, extensions=self.ext_paths)
        return self._cfg

    def q(self, raw: Any, dim: str, key: str) -> float | int:
        if isinstance(raw, dict):
            if set(raw) != {"eosat1"}:
                raise InstrumentError(f"{key}: a mapping value must be {{eosat1: <reference>}}")
            val = self.cfg.resolve(str(raw["eosat1"]))
            self.provenance[key] = f"{val.source} [{val.tag}]"
            if val.tag != "config":
                self.extension_keys.add(key)
            v = val.v
            if dim == "int":
                return int(v)
            if dim not in ("dimensionless",) and not val.unit:
                raise InstrumentError(f"{key}: EOSAT-1 reference {raw['eosat1']!r} carries no unit")
            return float(v)
        if dim == "int":
            if isinstance(raw, bool) or not isinstance(raw, int):
                raise InstrumentError(f"{key}: give an integer")
            return int(raw)
        try:
            return parse(raw, dim)
        except QuantityError as exc:
            raise InstrumentError(f"{key}: {exc}") from None


@dataclass
class Instrument:
    name: str
    alt_m: float
    r_earth_m: float
    focal_m: float
    f_number: float
    det: Detector
    bands: list[Band]
    line_rate_hz: float
    t_int_s: float
    t_int_is_line: bool
    lines_per_frame: int | None = None
    inc_rad: float | None = None
    mu: float | None = None
    aberration_nyq: float = 1.0
    jitter_px: float = 0.0
    sine_jitter_px: float = 0.0
    pointing_error_rad: float | None = None
    data: dict = field(default_factory=dict)
    provenance: dict = field(default_factory=dict)
    extension_keys: set = field(default_factory=set)
    raw: dict = field(default_factory=dict, repr=False)

    # derived -------------------------------------------------------------------
    @property
    def ifov_rad(self) -> float:
        return geo.ifov(self.det.pitch_m, self.focal_m)

    @property
    def gsd_m(self) -> float:
        return geo.gsd_nadir(self.alt_m, self.det.pitch_m, self.focal_m)

    @property
    def fov_rad(self) -> float:
        return geo.fov_full(self.det.n_px, self.det.pitch_m, self.focal_m)

    @property
    def v_ground(self) -> float:
        kw = {"mu": self.mu} if self.mu else {}
        return geo.ground_speed(self.alt_m, self.r_earth_m, **kw)

    @property
    def matched_line_rate_hz(self) -> float:
        return geo.matched_line_rate(self.v_ground, self.gsd_m)

    @property
    def smear_px(self) -> float:
        return geo.smear_pixels(self.t_int_s, self.v_ground, self.gsd_m)

    @property
    def n_bands(self) -> int:
        return len(self.bands)

    def band(self, name: str) -> Band:
        for b in self.bands:
            if b.name == str(name):
                return b
        raise KeyError(name)


def _section(doc: dict, name: str, res: _Resolver, required: set[str] = frozenset()) -> dict:
    sec = doc.get(name) or {}
    if not isinstance(sec, dict):
        raise InstrumentError(f"{name}: must be a mapping")
    spec = SECTIONS[name]
    unknown = set(sec) - set(spec)
    if unknown:
        raise InstrumentError(f"{name}: unknown keys {sorted(unknown)}")
    missing = required - set(sec)
    if missing:
        raise InstrumentError(f"{name}: missing {sorted(missing)}")
    out = {}
    for k, raw in sec.items():
        if name == "operations" and k == "integration_time" and raw == "line":
            out[k] = "line"
            continue
        out[k] = res.q(raw, spec[k], f"{name}.{k}")
    return out


def _band(i: int, raw: dict, res: _Resolver) -> Band:
    if not isinstance(raw, dict):
        raise InstrumentError(f"bands[{i}]: must be a mapping")
    unknown = set(raw) - BAND_KEYS
    if unknown:
        raise InstrumentError(f"bands[{i}]: unknown keys {sorted(unknown)}")
    for k in ("centre", "width"):
        if k not in raw:
            raise InstrumentError(f"bands[{i}]: missing {k}")
    key = f"bands[{i}]"
    centre = res.q(raw["centre"], "length", f"{key}.centre")
    name = str(raw.get("name", f"{centre * 1e9:.0f}"))
    rad = {}
    for lvl, v in (raw.get("radiance") or {}).items():
        rad[str(lvl)] = res.q(v, "spectral_radiance", f"{key}.radiance.{lvl}")
    spec = raw.get("snr_spec")
    snr_v = cell = None
    level = "typ"
    if spec is not None:
        unknown = set(spec) - {"value", "cell", "level"}
        if unknown:
            raise InstrumentError(f"{key}.snr_spec: unknown keys {sorted(unknown)}")
        snr_v = float(res.q(spec["value"], "dimensionless", f"{key}.snr_spec.value"))
        cell = res.q(spec["cell"], "length", f"{key}.snr_spec.cell") if "cell" in spec else None
        level = str(spec.get("level", "typ"))
    spectral = None
    if raw.get("spectral"):
        sp = raw["spectral"]
        unknown = set(sp) - {"wavelength", "radiance", "transmittance", "qe"}
        if unknown or "wavelength" not in sp:
            raise InstrumentError(f"{key}.spectral: needs wavelength; unknown keys {sorted(unknown)}")
        spectral = {"wavelength_m": [res.q(w, "length", f"{key}.spectral.wavelength") for w in sp["wavelength"]]}
        if "radiance" in sp:
            spectral["radiance"] = [res.q(v, "spectral_radiance", f"{key}.spectral.radiance")
                                    for v in sp["radiance"]]
        for k in ("transmittance", "qe"):
            if k in sp:
                spectral[k] = [float(res.q(v, "dimensionless", f"{key}.spectral.{k}")) for v in sp[k]]
        n = len(spectral["wavelength_m"])
        if any(len(v) != n for v in spectral.values()):
            raise InstrumentError(f"{key}.spectral: all lists must have the same length")
    return Band(name=name, centre_m=centre, width_m=res.q(raw["width"], "length", f"{key}.width"),
                transmittance=float(res.q(raw.get("transmittance", 1.0), "dimensionless", f"{key}.transmittance")),
                qe=float(res.q(raw.get("qe", 1.0), "dimensionless", f"{key}.qe")),
                radiance=rad, snr_spec=snr_v, snr_spec_cell_m=cell, snr_spec_level=level,
                spectral=spectral)


def from_mapping(doc: dict, base: Path, eosat1_root=None, extra_extensions: list[str] = ()) -> Instrument:
    if doc.get("schema", SCHEMA) != SCHEMA:
        raise InstrumentError(f"instrument schema must be {SCHEMA}")
    unknown = set(doc) - TOP_KEYS
    if unknown:
        raise InstrumentError(f"instrument: unknown keys {sorted(unknown)}")
    res = _Resolver(base, list(extra_extensions) + list(doc.get("extensions") or []), eosat1_root)
    orb = _section(doc, "orbit", res, {"altitude"})
    opt = _section(doc, "optics", res, {"focal_length"})
    det = _section(doc, "detector", res, {"pixels_across", "pitch", "bits"})
    ops = _section(doc, "operations", res)
    pnt = _section(doc, "pointing", res)
    dat = _section(doc, "data", res)
    bands = [_band(i, b, res) for i, b in enumerate(doc.get("bands") or [])]
    if len({b.name for b in bands}) != len(bands):
        raise InstrumentError("bands: names must be unique")
    detector = Detector(pitch_m=det["pitch"], n_px=det["pixels_across"], bits=det["bits"],
                        read_noise_e=det.get("read_noise_e", 0.0),
                        full_well_e=det.get("full_well_e", math.inf),
                        dark_e_per_s=det.get("dark_e_per_s", 0.0),
                        gain_e_per_dn=det.get("gain_e_per_dn"),
                        fill_factor=det.get("fill_factor", 1.0))
    line_rate = ops.get("line_rate")
    t_int = ops.get("integration_time", "line" if line_rate else None)
    is_line = t_int == "line"
    if is_line:
        if not line_rate:
            raise InstrumentError("operations.integration_time 'line' needs operations.line_rate")
        t_int = 1.0 / line_rate
    elif t_int is None:
        t_int = float("nan")          # no integration time: no smear, no radiometry
    if "jitter_px_rms" in pnt and "jitter_rms" in pnt:
        raise InstrumentError("pointing: give jitter_px_rms or jitter_rms, not both")
    ifov = det["pitch"] / opt["focal_length"]
    jitter_px = pnt.get("jitter_px_rms", pnt.get("jitter_rms", 0.0) / ifov)
    return Instrument(
        name=str(doc.get("name", "instrument")), alt_m=orb["altitude"],
        r_earth_m=orb.get("earth_radius", geo.R_EARTH_DEFAULT), inc_rad=orb.get("inclination"),
        mu=orb.get("mu"), focal_m=opt["focal_length"], f_number=opt.get("f_number", float("nan")),
        aberration_nyq=opt.get("aberration_mtf_nyquist", 1.0), det=detector, bands=bands,
        line_rate_hz=line_rate or float("nan"), t_int_s=t_int, t_int_is_line=is_line,
        lines_per_frame=ops.get("lines_per_frame"), jitter_px=jitter_px,
        sine_jitter_px=pnt.get("sine_jitter_px", 0.0), pointing_error_rad=pnt.get("pointing_error"),
        data=dat, provenance=res.provenance, extension_keys=res.extension_keys, raw=doc)


def load(path: str | Path, eosat1_root=None) -> Instrument:
    path = Path(path)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise InstrumentError(f"{path}: first key must be schema: {SCHEMA}")
    return from_mapping(doc, path.parent, eosat1_root)


def with_overrides(inst: Instrument, **kw) -> Instrument:
    """A copy with some fields replaced (for sweeps)."""
    from dataclasses import replace
    return replace(inst, **kw)
