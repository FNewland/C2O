"""Read-only loader for the EOSAT-1 configuration.

Reads ``sim/configs/eosat1/*.yaml`` (and, if present, O1's ``numbers.json``)
as **data**. No Python code from ``sim/`` (GPL-3.0) is imported; the configs
are parsed with PyYAML here.

Every value returned carries provenance (file relative to the config root,
key path, git blob SHA-1 of the file) and is converted to SI by the key-suffix
convention of the configs (``_km``, ``_deg``, ``_wh``, ``_w``, ``_m2``,
``_c``...). Values that EOSAT-1 does not define come from a volume's
extension overlay (``eosat1_extensions.yaml``) and are tagged ``[EXTENSION]``.

    cfg = load()
    cfg.get("orbit.yaml:altitude_km")           # Value(v=513000.0, unit="m", raw=513.0, ...)
    cfg.orbit.alt_mean_m, cfg.orbit.inc_rad
    cfg.prop.dry_mass_kg, cfg.prop.propellant_kg
    cfg.extension("struct.first_lateral_frequency_hz")

The loader never writes. It refuses keys it does not know, so a renamed
config key fails loudly.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import yaml

from . import units as _u

EXTENSION_TAG = "[EXTENSION]"
EXTENSION_SCHEMA = "c2o.eosat1_extensions/1"


# ---------------------------------------------------------------------------
# provenance and values
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Provenance:
    file: str          # path relative to the config root (or absolute for overlays)
    key: str           # dotted key path, list indices as [n]
    blob_sha: str      # git blob SHA-1 of the file contents (as `git hash-object`)

    def __str__(self) -> str:
        return f"{self.file}:{self.key} (blob {self.blob_sha[:10]})"


@dataclass(frozen=True)
class Value:
    v: Any                 # SI value (float) or the raw object for non-numeric data
    unit: str              # SI unit of v ("" if dimensionless or non-numeric)
    raw: Any               # value as written in the file
    raw_unit: str | None   # unit implied by the key suffix, None if none
    source: Provenance
    tag: str = "config"    # "config", "numbers.json" or "[EXTENSION]"

    def __float__(self) -> float:
        return float(self.v)


@dataclass(frozen=True)
class Finding:
    severity: str   # "info", "warning", "error"
    code: str
    message: str
    sources: tuple[str, ...] = ()


class ConfigKeyError(KeyError):
    """A key the loader does not know (missing file or key path)."""


class ExtensionError(ValueError):
    """An extension overlay that is malformed, conflicting or shadows a config key."""


def git_blob_sha(data: bytes) -> str:
    """SHA-1 exactly as ``git hash-object`` computes it."""
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


# key suffix -> (raw unit, SI unit). Checked longest first.
_SUFFIX_UNITS: dict[str, tuple[str, str]] = {
    "_km": ("km", "m"), "_m": ("m", "m"), "_mm": ("mm", "m"), "_um": ("um", "m"),
    "_deg": ("deg", "rad"), "_rad": ("rad", "rad"), "_deg_s": ("deg/s", "rad/s"),
    "_wh": ("Wh", "J"), "_w": ("W", "W"), "_j": ("J", "J"),
    "_m2": ("m2", "m2"), "_m3": ("m3", "m3"), "_cm3": ("cm3", "m3"),
    "_c": ("degC", "K"), "_k": ("K", "K"),
    "_kg": ("kg", "kg"), "_s": ("s", "s"), "_min": ("min", "s"), "_h": ("h", "s"),
    "_hz": ("Hz", "Hz"), "_mhz": ("MHz", "Hz"), "_khz": ("kHz", "Hz"), "_ghz": ("GHz", "Hz"),
    "_bar": ("bar", "Pa"), "_pa": ("Pa", "Pa"),
    "_bps": ("bps", "bps"), "_kbps": ("kbps", "bps"), "_mbps": ("Mbps", "bps"),
    "_mb": ("MB", "bit"),
    "_n": ("N", "N"), "_v": ("V", "V"), "_a": ("A", "A"), "_ah": ("Ah", "C"),
    "_ohm": ("ohm", "ohm"), "_kgm2": ("kg m2", "kg m2"), "_am2": ("A m2", "A m2"),
    "_kg_m3": ("kg/m3", "kg/m3"), "_kgm3": ("kg/m3", "kg/m3"),
    "_pct": ("%", ""), "_ppm": ("ppm", ""),
    "_years": ("yr", "s"),
    # added 2026-12-04 (tool builders' reports). Compound suffixes are checked
    # before their tails because the table is matched longest first.
    "_per_c": ("1/K", "1/K"), "_per_k": ("1/K", "1/K"),        # was read as a temperature
    "_j_per_c": ("J/K", "J/K"), "_j_per_k": ("J/K", "J/K"), "_w_per_k": ("W/K", "W/K"),
    "_per_s": ("1/s", "1/s"),                                  # was read as seconds
    "_rpm": ("rpm", "rad/s"), "_arcsec": ("arcsec", "rad"), "_dps": ("deg/s", "rad/s"),
    "_dps_per_k": ("deg/s/K", "rad/s/K"),
    "_nm": ("N m", "N m"), "_nms": ("N m s", "N m s"),         # torque / momentum, not nanometres
    "_w_m2": ("W/m2", "W/m2"),                                 # was labelled as an area
    "_ut": ("uT", "T"), "_nt": ("nT", "T"),
}
# A suffix that only matches the denominator of a "<x>_per_<y>" key (for example
# ``thermal_runaway_rate_deg_per_min``) would mislabel the value: such keys are
# returned as written unless a compound entry above covers them.
# decibel names stay as written (TOOL_MAP principle 5)
_DB_SUFFIXES = ("_db", "_dbw", "_dbi", "_dbm", "_db_k", "_dbhz")
# known exceptions where a suffix would mislead
_NO_CONVERT_KEYS = {"voltage_nom", "soc_100_v", "soc_0_v"}  # handled as V explicitly
_EXPLICIT_UNITS = {"voltage_nom": ("V", "V"), "soc_100_v": ("V", "V"), "soc_0_v": ("V", "V"),
                   "capacitance_j_per_k": ("J/K", "J/K"), "g_w_per_k": ("W/K", "W/K"),
                   "cp_j_per_kg_k": ("J/kg/K", "J/kg/K")}


def suffix_unit(key: str) -> tuple[str, str] | None:
    """Return (raw unit, SI unit) implied by the last key component, or None."""
    leaf = re.sub(r"\[\d+\]$", "", key.split(".")[-1]).lower()
    if leaf in _EXPLICIT_UNITS:
        return _EXPLICIT_UNITS[leaf]
    if leaf.endswith(_DB_SUFFIXES):
        return None
    for suf in sorted(_SUFFIX_UNITS, key=len, reverse=True):
        if leaf.endswith(suf):
            if not suf.startswith("_per_") and leaf[:-len(suf)].endswith("_per"):
                return None          # only the denominator matched: do not guess
            return _SUFFIX_UNITS[suf]
    return None


def _to_si(raw: Any, key: str) -> tuple[Any, str, str | None]:
    su = suffix_unit(key)
    if su is None or isinstance(raw, bool):
        return raw, "", None
    raw_unit, si_unit = su
    unit_name = {"yr": "yr"}.get(raw_unit, raw_unit)
    if isinstance(raw, (int, float)):
        return _u.convert(raw, unit_name), si_unit, raw_unit
    if isinstance(raw, list) and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                     for x in _flatten(raw)):
        return _map_nested(raw, lambda x: _u.convert(x, unit_name)), si_unit, raw_unit
    return raw, "", None


def _flatten(x):
    if isinstance(x, list):
        for y in x:
            yield from _flatten(y)
    else:
        yield x


def _map_nested(x, f):
    return [_map_nested(y, f) for y in x] if isinstance(x, list) else f(x)


# ---------------------------------------------------------------------------
# YAML reading with duplicate-key detection
# ---------------------------------------------------------------------------
class _DupLoader(yaml.SafeLoader):
    pass


def _construct_mapping(loader: _DupLoader, node, deep=False):
    seen: dict = {}
    for key_node, _ in node.value:
        k = loader.construct_object(key_node, deep=deep)
        if k in seen:
            loader.duplicates.append((k, key_node.start_mark.line + 1))
        seen[k] = True
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


_DupLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def _read_yaml(data: bytes) -> tuple[Any, list[tuple[Any, int]]]:
    loader = _DupLoader(data.decode("utf-8"))
    loader.duplicates = []
    try:
        obj = loader.get_single_data()
    finally:
        loader.dispose()
    return obj, loader.duplicates


_TOKEN = re.compile(r"([^.\[\]]+)|\[(\d+)\]")


def _walk(obj: Any, keypath: str, file: str) -> Any:
    cur = obj
    for m in _TOKEN.finditer(keypath):
        name, idx = m.group(1), m.group(2)
        if idx is not None:
            if not isinstance(cur, list) or int(idx) >= len(cur):
                raise ConfigKeyError(f"{file}:{keypath}: index [{idx}] not found")
            cur = cur[int(idx)]
        else:
            if isinstance(cur, list):
                # allow selecting a list element by its name/id field
                match = [e for e in cur if isinstance(e, dict)
                         and (e.get("name") == name or e.get("id") == name)]
                if len(match) != 1:
                    raise ConfigKeyError(f"{file}:{keypath}: no unique element {name!r}")
                cur = match[0]
            elif isinstance(cur, dict) and name in cur:
                cur = cur[name]
            else:
                raise ConfigKeyError(f"{file}:{keypath}: key {name!r} not found")
    return cur


# ---------------------------------------------------------------------------
# typed views (plain SI floats + a sources map)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Station:
    name: str
    lat_rad: float
    lon_rad: float
    alt_m: float
    min_elevation_rad: float


@dataclass(frozen=True)
class OrbitSpec:
    tle1: str
    tle2: str
    epoch: datetime
    alt_mean_m: float
    inc_rad: float
    raan_rad: float
    ecc: float
    mean_motion_rev_day: float
    ltan_h: float | None
    stations: tuple[Station, ...]
    sources: dict = field(default_factory=dict, compare=False, repr=False)
    #: orbit.yaml ``earth_radius_km`` (the simulator's spherical mean radius), m
    earth_radius_m: float | None = None

    @property
    def period_s(self) -> float:
        """Orbital period from the TLE mean motion, s (86400 / n)."""
        return 86400.0 / self.mean_motion_rev_day


@dataclass(frozen=True)
class MassProps:
    mass_kg: float
    inertia_kgm2: tuple[tuple[float, float, float], ...]
    cg_m: tuple[float, float, float] | None
    sources: dict = field(default_factory=dict, compare=False, repr=False)


@dataclass(frozen=True)
class PropSpec:
    """Typed view of ``subsystems/prop.yaml`` (SI). Since 2026-12 EOSAT-1
    flies an iodine gridded-ion thruster (docs/compliance/
    EOSAT1_IODINE_BASELINE.md): constant thrust and Isp per mode, no tank
    pressure. ``isp_bol_s``/``isp_eol_s``/``thrust_bol_n`` remain as
    read-only aliases (equal to the N1 values) for callers written for the
    blowdown module."""
    propellant: str
    dry_mass_kg: float
    propellant_kg: float
    wet_mass_kg: float
    residual_kg: float
    thrust_n: float
    isp_s: float
    firing_power_w: float
    sources: dict = field(default_factory=dict, compare=False, repr=False)

    @property
    def isp_bol_s(self) -> float:
        return self.isp_s

    @property
    def isp_eol_s(self) -> float:
        return self.isp_s

    @property
    def thrust_bol_n(self) -> float:
        return self.thrust_n


@dataclass(frozen=True)
class BatterySpec:
    """Typed view of ``eps.yaml battery`` (SI; efficiencies and SoC as fractions)."""
    type: str
    capacity_j: float
    voltage_nom_v: float
    soc_100_v: float
    soc_0_v: float
    internal_r_ohm: float
    charge_efficiency: float
    discharge_efficiency: float
    cv_taper_start: float            # SoC fraction where the CV taper starts (0.90)
    sources: dict = field(default_factory=dict, compare=False, repr=False)

    @property
    def capacity_wh(self) -> float:
        return self.capacity_j / 3600.0

    @property
    def capacity_ah(self) -> float:
        """Capacity at the nominal voltage, Ah."""
        return self.capacity_wh / self.voltage_nom_v


@dataclass(frozen=True)
class EpsSpec:
    battery_capacity_j: float
    battery_voltage_nom_v: float
    cell_efficiency: float
    array_losses: dict
    panel_areas_m2: dict
    loads_w: dict
    sources: dict = field(default_factory=dict, compare=False, repr=False)
    battery: BatterySpec | None = None


@dataclass(frozen=True)
class ThermalNode:
    name: str
    capacitance_j_per_k: float
    initial_k: float


@dataclass(frozen=True)
class Coating:
    fraction: float
    alpha: float
    epsilon: float


@dataclass(frozen=True)
class ThermalSurface:
    """One external surface of ``tcs.yaml network.surfaces`` with its coatings.

    ``alpha`` / ``epsilon`` are the area-weighted values over ``coatings``
    (a surface given with a single ``alpha``/``epsilon`` has one coating of
    fraction 1). ``normal`` is None for a wing face (its normal follows the SADA).
    """
    node: str
    area_m2: float
    coatings: tuple[Coating, ...]
    normal: tuple[float, float, float] | None = None
    array_face: str | None = None
    wing: str | None = None
    side: str | None = None

    @property
    def alpha(self) -> float:
        return sum(c.fraction * c.alpha for c in self.coatings)

    @property
    def epsilon(self) -> float:
        return sum(c.fraction * c.epsilon for c in self.coatings)

    @property
    def fraction_sum(self) -> float:
        return sum(c.fraction for c in self.coatings)


@dataclass(frozen=True)
class HeaterSpec:
    """A thermostat heater from ``tcs.yaml heaters`` placed on its network node."""
    name: str
    node: str | None       # from network.heater_nodes; None if the heater has no node
    power_w: float
    on_k: float
    off_k: float


@dataclass(frozen=True)
class ThermalNetworkSpec:
    nodes: tuple[ThermalNode, ...]
    surfaces: tuple[dict, ...]
    conductors: tuple[dict, ...]
    radiative: tuple[dict, ...]
    heaters: dict
    sources: dict = field(default_factory=dict, compare=False, repr=False)
    #: typed surfaces with coatings (same order as ``surfaces``)
    surface_specs: tuple[ThermalSurface, ...] = ()
    #: thermostat heaters with power and set points in K
    heater_specs: tuple[HeaterSpec, ...] = ()


@dataclass(frozen=True)
class Geometry:
    bus_size_m: tuple[float, float, float]
    body_panels: tuple[dict, ...]
    wings: tuple[dict, ...]
    antennas: tuple[dict, ...]
    thrusters: tuple[dict, ...]
    payload: dict
    trackers: tuple[dict, ...]
    sources: dict = field(default_factory=dict, compare=False, repr=False)


@dataclass(frozen=True)
class PayloadSpec:
    pixels_across_track: int
    pixel_pitch_m: float
    focal_length_m: float
    bits_per_pixel: int
    line_rate_hz: float
    data_rate_bps: float
    bands_nm: tuple[float, ...]
    sources: dict = field(default_factory=dict, compare=False, repr=False)

    @property
    def fov_rad(self) -> float:
        return 2.0 * math.atan(self.pixels_across_track * self.pixel_pitch_m
                               / (2.0 * self.focal_length_m))


@dataclass(frozen=True)
class TtcSpec:
    ul_freq_hz: float
    dl_freq_hz: float
    eirp_dbw: float
    sc_gain_dbi: float
    tm_rate_lo_bps: float
    tm_rate_hi_bps: float
    sources: dict = field(default_factory=dict, compare=False, repr=False)


# ---------------------------------------------------------------------------
# the loader
# ---------------------------------------------------------------------------
def find_repo_root(start: Path | None = None) -> Path | None:
    """Walk up from ``start`` (default: this file) to the C2O checkout root."""
    p = (start or Path(__file__)).resolve()
    for d in [p, *p.parents]:
        if (d / "sim" / "configs" / "eosat1").is_dir():
            return d
    return None


def default_root() -> Path:
    """The configuration root: ``$C2O_EOSAT1``, then ``$C2O_CONFIG`` (the general name, for a
    mission other than EOSAT-1 exported to the same layout), then ``sim/configs/eosat1``."""
    env = os.environ.get("C2O_EOSAT1") or os.environ.get("C2O_CONFIG")
    if env:
        return Path(env)
    repo = find_repo_root()
    if repo is None:
        raise FileNotFoundError(
            "cannot find sim/configs/eosat1; pass root= or set C2O_EOSAT1 (or C2O_CONFIG)")
    return repo / "sim" / "configs" / "eosat1"


def default_numbers() -> Path | None:
    env = os.environ.get("C2O_O1_NUMBERS")
    if env:
        return Path(env)
    repo = find_repo_root()
    if repo is None:
        return None
    hits = sorted((repo / "books").glob("O1-*/numbers.json"))
    return hits[0] if hits else None


class Eosat1Config:
    """Read-only view over the EOSAT-1 configs. Use :func:`load`."""

    def __init__(self, root: Path, numbers: Path | None, extensions: Iterable[Path]):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise FileNotFoundError(f"EOSAT-1 config root not found: {self.root}")
        self._files: dict[str, tuple[Any, str]] = {}
        self._duplicates: dict[str, list[tuple[Any, int]]] = {}
        self.numbers_path = Path(numbers).resolve() if numbers else None
        self._numbers: list[dict] | None = None
        self._numbers_sha = ""
        self._ext: dict[str, Value] = {}
        for p in extensions:
            self._load_extension(Path(p))

    # -- files --------------------------------------------------------------
    def files(self) -> list[str]:
        return sorted(str(p.relative_to(self.root)).replace(os.sep, "/")
                      for p in self.root.rglob("*.yaml"))

    def _file(self, rel: str) -> tuple[Any, str]:
        if rel not in self._files:
            path = (self.root / rel).resolve()
            if self.root not in path.parents or not path.is_file():
                raise ConfigKeyError(f"unknown EOSAT-1 config file {rel!r}")
            data = path.read_bytes()
            obj, dups = _read_yaml(data)
            self._files[rel] = (obj, git_blob_sha(data))
            self._duplicates[rel] = dups
        return self._files[rel]

    def file_sha(self, rel: str) -> str:
        """Git blob SHA-1 of a config file (as ``git hash-object``), e.g. ``"orbit.yaml"``."""
        return self._file(rel)[1]

    def provenance(self, ref: str) -> Provenance:
        """Provenance of ``"file.yaml:key.path"`` without converting the value."""
        rel, _, keypath = ref.partition(":")
        obj, sha = self._file(rel)
        if keypath:
            _walk(obj, keypath, rel)
        return Provenance(rel, keypath, sha)

    def get_data_volume(self, ref: str, binary: bool = True) -> Value:
        """A ``*_mb`` data-size key as bits, with the megabyte convention made explicit.

        :meth:`get` converts ``_mb`` as decimal megabytes (1 MB = 8e6 bit), its
        behaviour since 0.1.0, which other tools rely on. The simulator, D2 and O1
        treat image and storage sizes as MiB (1 MiB = 8 x 2^20 bit); ``binary=True``
        (the default here) applies that. ``raw_unit`` says which was used.
        """
        val = self.get(ref)
        if val.raw_unit != "MB" or not isinstance(val.raw, (int, float)):
            raise ConfigKeyError(f"{ref}: not a numeric *_mb key")
        unit = "MiB" if binary else "MB"
        return Value(v=_u.convert(val.raw, unit), unit="bit", raw=val.raw, raw_unit=unit,
                     source=val.source, tag=val.tag)

    def raw(self, ref: str) -> Any:
        """The raw object at ``"file.yaml:key.path"`` (no unit conversion)."""
        rel, _, keypath = ref.partition(":")
        obj, _ = self._file(rel)
        return _walk(obj, keypath, rel) if keypath else obj

    def get(self, ref: str) -> Value:
        """Value at ``"file.yaml:key.path"`` converted to SI by the key suffix.

        ``ref`` may also be ``"ext:<key>"`` for an extension or
        ``"numbers:<name>"`` for an O1 numbers.json row.
        """
        if ref.startswith("ext:"):
            return self.extension(ref[4:])
        if ref.startswith("numbers:"):
            return self.number(ref[8:])
        rel, sep, keypath = ref.partition(":")
        if not sep or not keypath:
            raise ConfigKeyError(f"reference {ref!r} must be 'file.yaml:key.path'")
        obj, sha = self._file(rel)
        raw = _walk(obj, keypath, rel)
        v, unit, raw_unit = _to_si(raw, keypath)
        return Value(v=v, unit=unit, raw=raw, raw_unit=raw_unit,
                     source=Provenance(rel, keypath, sha), tag="config")

    def resolve(self, ref: str) -> Value:
        """Resolve a case-file reference (config key, ``ext:`` or ``numbers:``)."""
        if ":" not in ref and ref in self._ext:
            return self._ext[ref]
        if ":" not in ref:
            # case-file shorthand "aocs.mass_properties.mass_kg" -> subsystems/aocs.yaml
            head, _, rest = ref.partition(".")
            for rel in (f"{head}.yaml", f"subsystems/{head}.yaml"):
                if (self.root / rel).is_file():
                    return self.get(f"{rel}:{rest}")
            raise ConfigKeyError(f"cannot resolve EOSAT-1 reference {ref!r}")
        return self.get(ref)

    def _sources(self, refs: dict[str, str]) -> dict[str, Provenance]:
        return {k: self.get(r).source for k, r in refs.items()}

    # -- O1 numbers.json ----------------------------------------------------------
    def _load_numbers(self) -> list[dict]:
        if self._numbers is None:
            if self.numbers_path is None or not self.numbers_path.is_file():
                self._numbers = []
            else:
                data = self.numbers_path.read_bytes()
                self._numbers_sha = git_blob_sha(data)
                self._numbers = list(json.loads(data.decode("utf-8")).get("rows", []))
        return self._numbers

    def number(self, name: str) -> Value:
        rows = [r for r in self._load_numbers() if r.get("name") == name]
        if len(rows) != 1:
            raise ConfigKeyError(f"numbers.json: no unique row named {name!r}")
        r = rows[0]
        return Value(v=r.get("value"), unit=r.get("unit", ""), raw=r.get("value"),
                     raw_unit=r.get("unit"),
                     source=Provenance(str(self.numbers_path), name, self._numbers_sha),
                     tag="numbers.json")

    def numbers_rows(self) -> list[dict]:
        return list(self._load_numbers())

    # -- extensions ----------------------------------------------------------------
    def _load_extension(self, path: Path) -> None:
        data = path.read_bytes()
        doc, dups = _read_yaml(data)
        if dups:
            raise ExtensionError(f"{path}: duplicate keys {dups}")
        if not isinstance(doc, dict) or doc.get("schema") != EXTENSION_SCHEMA:
            raise ExtensionError(f"{path}: first key must be schema: {EXTENSION_SCHEMA}")
        unknown = set(doc) - {"schema", "volume", "extensions"}
        if unknown:
            raise ExtensionError(f"{path}: unknown top-level keys {sorted(unknown)}")
        sha = git_blob_sha(data)
        volume = doc.get("volume", "?")
        for i, e in enumerate(doc.get("extensions") or []):
            unknown = set(e) - {"key", "value", "unit", "reason", "source", "note"}
            if unknown or "key" not in e or "value" not in e or "reason" not in e:
                raise ExtensionError(
                    f"{path}: extension #{i} needs key, value, reason (unknown: {sorted(unknown)})")
            key = str(e["key"])
            if ":" in key:
                raise ExtensionError(
                    f"{path}: extension {key!r} names a config file; extensions may not "
                    "override EOSAT-1 configs")
            raw = e["value"]
            if "unit" in e:
                v = _u.convert(raw, e["unit"]) if isinstance(raw, (int, float)) else raw
                raw_unit, si_unit = e["unit"], _si_unit_name(e["unit"])
            else:
                v, si_unit, raw_unit = _to_si(raw, key)
            val = Value(v=v, unit=si_unit, raw=raw, raw_unit=raw_unit,
                        source=Provenance(f"{path} [{volume}]", key, sha), tag=EXTENSION_TAG)
            if key in self._ext and self._ext[key].v != val.v:
                raise ExtensionError(
                    f"extension {key!r} defined twice with different values: "
                    f"{self._ext[key].source} and {val.source}; the editor reconciles")
            self._ext.setdefault(key, val)

    def extension(self, key: str) -> Value:
        try:
            return self._ext[key]
        except KeyError:
            raise ConfigKeyError(f"no EOSAT-1 extension {key!r} loaded") from None

    def extensions(self) -> dict[str, Value]:
        return dict(self._ext)

    # -- typed views ---------------------------------------------------------------
    @property
    def orbit(self) -> OrbitSpec:
        o, _ = self._file("orbit.yaml")
        t1, t2 = o["tle_line1"], o["tle_line2"]
        inc_tle = float(t2[8:16])
        raan = float(t2[17:25])
        ecc = float("0." + t2[26:33].strip())
        n = float(t2[52:63])
        epoch = _tle_epoch(t1)
        stations = tuple(
            Station(s["name"], math.radians(s["lat_deg"]), math.radians(s["lon_deg"]),
                    s["alt_km"] * 1e3, math.radians(s["min_elevation_deg"]))
            for s in o.get("ground_stations", []))
        from .orbit import ltan_from_raan  # local import: orbit does not need eosat1
        refs = {"alt_mean_m": "orbit.yaml:altitude_km", "inc_rad": "orbit.yaml:inclination_deg",
                "tle1": "orbit.yaml:tle_line1", "tle2": "orbit.yaml:tle_line2"}
        srcs = self._sources(refs)
        srcs["raan_rad"] = Provenance("orbit.yaml", "tle_line2[17:25]", srcs["tle2"].blob_sha)
        srcs["ecc"] = Provenance("orbit.yaml", "tle_line2[26:33]", srcs["tle2"].blob_sha)
        srcs["mean_motion_rev_day"] = Provenance("orbit.yaml", "tle_line2[52:63]",
                                                 srcs["tle2"].blob_sha)
        srcs["inc_tle_deg"] = inc_tle
        re_m = None
        if "earth_radius_km" in o:
            re_val = self.get("orbit.yaml:earth_radius_km")
            re_m, srcs["earth_radius_m"] = float(re_val.v), re_val.source
        return OrbitSpec(
            tle1=t1, tle2=t2, epoch=epoch,
            alt_mean_m=float(self.get(refs["alt_mean_m"]).v),
            inc_rad=float(self.get(refs["inc_rad"]).v),
            raan_rad=math.radians(raan), ecc=ecc, mean_motion_rev_day=n,
            ltan_h=ltan_from_raan(math.radians(raan), epoch),
            stations=stations, sources=srcs, earth_radius_m=re_m)

    @property
    def mass_properties(self) -> MassProps:
        refs = {"mass_kg": "subsystems/aocs.yaml:mass_properties.mass_kg",
                "inertia_kgm2": "subsystems/aocs.yaml:mass_properties.inertia_kgm2"}
        mp = self.raw("subsystems/aocs.yaml:mass_properties")
        cg = tuple(mp["cg_m"]) if "cg_m" in mp else None
        return MassProps(mass_kg=float(self.get(refs["mass_kg"]).v),
                         inertia_kgm2=tuple(tuple(float(x) for x in row)
                                            for row in mp["inertia_kgm2"]),
                         cg_m=cg, sources=self._sources(refs))

    @property
    def prop(self) -> PropSpec:
        f = "subsystems/prop.yaml:"
        refs = {"dry_mass_kg": f + "sc_dry_mass_kg", "propellant_kg": f + "propellant_mass_kg",
                "residual_kg": f + "residual_propellant_kg",
                "thrust_n": f + "thrust_n", "isp_s": f + "isp_s",
                "firing_power_w": f + "firing_power_w",
                "propellant": f + "propellant"}
        g = {k: self.get(r).v for k, r in refs.items()}
        return PropSpec(propellant=g["propellant"], dry_mass_kg=g["dry_mass_kg"],
                        propellant_kg=g["propellant_kg"],
                        wet_mass_kg=g["dry_mass_kg"] + g["propellant_kg"],
                        residual_kg=g["residual_kg"], thrust_n=g["thrust_n"],
                        isp_s=g["isp_s"], firing_power_w=g["firing_power_w"],
                        sources=self._sources(refs))

    @property
    def eps(self) -> EpsSpec:
        f = "subsystems/eps.yaml:"
        e = self.raw("subsystems/eps.yaml")
        refs = {"battery_capacity_j": f + "battery.capacity_wh",
                "battery_voltage_nom_v": f + "battery.voltage_nom",
                "cell_efficiency": f + "cell_efficiency"}
        panels = {k[:-3]: float(v) for k, v in e["solar_panels"].items() if k.endswith("_m2")}
        loads = {k[:-2]: float(v) for k, v in e.items()
                 if k.endswith("_w") and isinstance(v, (int, float))}
        return EpsSpec(battery_capacity_j=float(self.get(refs["battery_capacity_j"]).v),
                       battery_voltage_nom_v=float(self.get(refs["battery_voltage_nom_v"]).v),
                       cell_efficiency=float(self.get(refs["cell_efficiency"]).v),
                       array_losses=dict(e["array_losses"]), panel_areas_m2=panels,
                       loads_w=loads, sources=self._sources(refs), battery=self._battery())

    def _battery(self) -> BatterySpec:
        f = "subsystems/eps.yaml:battery."
        refs = {"capacity_j": f + "capacity_wh", "voltage_nom_v": f + "voltage_nom",
                "soc_100_v": f + "soc_100_v", "soc_0_v": f + "soc_0_v",
                "internal_r_ohm": f + "internal_r_ohm",
                "charge_efficiency": f + "charge_efficiency",
                "discharge_efficiency": f + "discharge_efficiency",
                "cv_taper_start": f + "cv_taper_start_soc_pct"}
        b = self.raw("subsystems/eps.yaml:battery")
        g = {k: float(self.get(r).v) for k, r in refs.items() if r.rsplit(".", 1)[1] in b}
        g.setdefault("discharge_efficiency", 1.0)
        g.setdefault("cv_taper_start", 1.0)
        return BatterySpec(type=str(b.get("type", "")), sources=self._sources(
            {k: r for k, r in refs.items() if r.rsplit(".", 1)[1] in b}), **g)

    @property
    def tcs_network(self) -> ThermalNetworkSpec:
        net = self.raw("subsystems/tcs.yaml:network")
        nodes = []
        for n in net["nodes"]:
            c = (float(n["capacitance_j_per_k"]) if "capacitance_j_per_k" in n
                 else float(n["mass_kg"]) * float(n["cp_j_per_kg_k"]))
            nodes.append(ThermalNode(n["name"], c, float(n["initial_c"]) + 273.15))
        _, sha = self._file("subsystems/tcs.yaml")
        surfs = []
        for s in net.get("surfaces", []) or []:
            if "coatings" in s:
                coats = tuple(Coating(float(c["fraction"]), float(c["alpha"]), float(c["epsilon"]))
                              for c in s["coatings"])
            else:
                coats = (Coating(1.0, float(s["alpha"]), float(s["epsilon"])),)
            normal = tuple(float(x) for x in s["normal"]) if "normal" in s else None
            surfs.append(ThermalSurface(node=s["node"], area_m2=float(s["area_m2"]),
                                        coatings=coats, normal=normal,
                                        array_face=s.get("array_face"), wing=s.get("wing"),
                                        side=s.get("side")))
        hn = dict(net.get("heater_nodes", {}) or {})
        heaters = tuple(
            HeaterSpec(name=h["name"], node=hn.get(h["name"]), power_w=float(h["power_w"]),
                       on_k=float(h["on_temp_c"]) + 273.15, off_k=float(h["off_temp_c"]) + 273.15)
            for h in (self.raw("subsystems/tcs.yaml").get("heaters") or []))
        return ThermalNetworkSpec(
            nodes=tuple(nodes), surfaces=tuple(net.get("surfaces", [])),
            conductors=tuple(net.get("conductors", [])),
            radiative=tuple(net.get("radiative", []) or []),
            heaters=hn,
            sources={"network": Provenance("subsystems/tcs.yaml", "network", sha),
                     "heaters": Provenance("subsystems/tcs.yaml", "heaters", sha)},
            surface_specs=tuple(surfs), heater_specs=heaters)

    @property
    def geometry(self) -> Geometry:
        g = self.raw("geometry.yaml")
        _, sha = self._file("geometry.yaml")
        return Geometry(bus_size_m=tuple(g["bus"]["size_m"]),
                        body_panels=tuple(g.get("body_panels", [])),
                        wings=tuple(g.get("wings", [])), antennas=tuple(g.get("antennas", [])),
                        thrusters=tuple(g.get("thrusters", [])), payload=dict(g.get("payload", {})),
                        trackers=tuple(g.get("star_trackers", [])),
                        sources={"geometry": Provenance("geometry.yaml", "", sha)})

    @property
    def payload(self) -> PayloadSpec:
        f = "subsystems/payload.yaml:"
        refs = {"pixels_across_track": f + "pixels_across_track",
                "pixel_pitch_m": f + "pixel_pitch_um", "focal_length_m": f + "focal_length_mm",
                "bits_per_pixel": f + "bits_per_pixel", "line_rate_hz": f + "line_rate_hz",
                "data_rate_bps": f + "data_rate_mbps"}
        g = {k: self.get(r).v for k, r in refs.items()}
        bands = tuple(float(b) for b in self.raw("mission.yaml:payload.bands"))
        return PayloadSpec(bands_nm=bands, sources=self._sources(refs),
                           **{k: (int(v) if k in ("pixels_across_track", "bits_per_pixel")
                                  else float(v)) for k, v in g.items()})

    @property
    def ttc(self) -> TtcSpec:
        f = "subsystems/ttc.yaml:"
        refs = {"ul_freq_hz": f + "ul_freq_mhz", "dl_freq_hz": f + "dl_freq_mhz",
                "eirp_dbw": f + "eirp_dbw", "sc_gain_dbi": f + "sc_gain_dbi",
                "tm_rate_lo_bps": f + "tm_rate_lo_bps", "tm_rate_hi_bps": f + "tm_rate_hi_bps"}
        return TtcSpec(sources=self._sources(refs),
                       **{k: float(self.get(r).v) for k, r in refs.items()})

    @property
    def aocs(self) -> dict:
        """The aocs.yaml mapping as written (raw); use get() for SI values."""
        return self.raw("subsystems/aocs.yaml")

    # -- consistency -------------------------------------------------------------
    def check_consistency(self) -> list[Finding]:
        """Cross-file checks. Returns findings; never raises for a data disagreement."""
        out: list[Finding] = []
        for rel in self.files():
            self._file(rel)
            for k, line in self._duplicates.get(rel, []):
                out.append(Finding("warning", "duplicate-key",
                                   f"{rel}: key {k!r} repeated at line {line} (last value wins)",
                                   (rel,)))

        def same(code, a, b, tol):
            va, vb = self.get(a), self.get(b)
            if abs(float(va.v) - float(vb.v)) > tol:
                out.append(Finding("error", code, f"{a} = {va.raw} but {b} = {vb.raw}", (a, b)))

        same("altitude", "orbit.yaml:altitude_km", "mission.yaml:orbit.altitude_km", 1.0)
        same("inclination", "orbit.yaml:inclination_deg", "mission.yaml:orbit.inclination_deg",
             1e-9)
        same("dry-mass", "subsystems/aocs.yaml:mass_properties.mass_kg",
             "subsystems/prop.yaml:sc_dry_mass_kg", 1e-9)
        orb = self.orbit
        if abs(orb.sources["inc_tle_deg"] - math.degrees(orb.inc_rad)) > 0.005:
            out.append(Finding("error", "inclination-tle",
                               f"TLE inclination {orb.sources['inc_tle_deg']} deg differs from "
                               f"orbit.yaml inclination_deg {math.degrees(orb.inc_rad):.3f}",
                               ("orbit.yaml:tle_line2", "orbit.yaml:inclination_deg")))
        # payload swath: geometry at the mean altitude vs the 240 km owner ruling
        try:
            pl = self.payload
            swath = 2.0 * orb.alt_mean_m * math.tan(pl.fov_rad / 2.0)
            gsd = orb.alt_mean_m * pl.pixel_pitch_m / pl.focal_length_m
            out.append(Finding(
                "info", "payload-swath",
                f"payload geometry at {orb.alt_mean_m / 1e3:.0f} km gives swath "
                f"{swath / 1e3:.1f} km and GSD {gsd:.1f} m; payload.yaml records a 240 km "
                "swath owner ruling made at the retired 450 km altitude",
                ("subsystems/payload.yaml", "orbit.yaml:altitude_km")))
        except ConfigKeyError as exc:  # pragma: no cover
            out.append(Finding("warning", "payload-swath", str(exc)))
        # O1 numbers.json rows that point at a dotted config key
        for r in self._load_numbers():
            src, key = r.get("source", ""), r.get("key", "")
            if not src.endswith(".yaml") or not key or "[" in key or " " in key:
                continue
            rels = [src] if (self.root / src).is_file() else [f"subsystems/{src}"]
            try:
                raw = self.raw(f"{rels[0]}:{key}")
            except ConfigKeyError:
                continue
            if isinstance(raw, (int, float)) and isinstance(r.get("value"), (int, float)):
                if not math.isclose(float(raw), float(r["value"]), rel_tol=1e-6, abs_tol=1e-9):
                    out.append(Finding("warning", "numbers-json",
                                       f"numbers.json {r['name']!r} = {r['value']} but "
                                       f"{rels[0]}:{key} = {raw}", (rels[0],)))
        return out


def _si_unit_name(unit: str) -> str:
    dim = _u.dimension_of(unit)
    return {"length": "m", "mass": "kg", "time": "s", "angle": "rad", "temperature": "K",
            "power": "W", "energy": "J", "area": "m2", "frequency": "Hz", "pressure": "Pa",
            "force": "N", "velocity": "m/s", "dimensionless": ""}.get(
                dim, _u.SI_UNIT.get(dim, unit))


def _tle_epoch(line1: str) -> datetime:
    yy = int(line1[18:20])
    doy = float(line1[20:32])
    year = 2000 + yy if yy < 57 else 1900 + yy
    from datetime import timedelta
    return datetime(year, 1, 1, tzinfo=timezone.utc) + timedelta(days=doy - 1.0)


def load(root: str | Path | None = None, numbers: str | Path | None = "default",
         extensions: Iterable[str | Path] = ()) -> Eosat1Config:
    """Load the EOSAT-1 configuration read-only.

    ``root`` defaults to ``sim/configs/eosat1`` of the enclosing C2O checkout (or
    ``$C2O_EOSAT1``). ``numbers`` defaults to O1's ``numbers.json``; pass ``None``
    to skip it. ``extensions`` are overlay YAML files (schema
    ``c2o.eosat1_extensions/1``).
    """
    r = Path(root) if root else default_root()
    n = default_numbers() if numbers == "default" else (Path(numbers) if numbers else None)
    return Eosat1Config(r, n, [Path(p) for p in extensions])
