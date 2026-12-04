"""The EOSAT-1 TM/TC database, read as data through ``c2o_core.eosat1``.

``telemetry/hk_structures.yaml`` (SID -> ordered parameters with pack format and
scale), ``telemetry/parameters.yaml`` (id <-> name, units), ``events/event_catalog.yaml``
(id, name, severity), ``commands/tc_catalog.yaml`` (mnemonic -> service, subtype,
func_id, fields) and ``monitoring/s12_definitions.yaml`` (limit monitors). The flight
software and the ground use the same files, which is the point of a database.
Each file keeps its git blob SHA as provenance.
"""
from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field
from pathlib import Path

from ._core import eosat1

SEVERITY = {"INFO": 1, "INFORMATIONAL": 1, "LOW": 2, "MEDIUM": 3, "HIGH": 4}
_INT_RANGE = {"b": (-128, 127), "B": (0, 255), "h": (-32768, 32767), "H": (0, 65535),
              "i": (-2**31, 2**31 - 1), "I": (0, 2**32 - 1)}
FIELD_FMT = {"uint8": "B", "int8": "b", "uint16": "H", "int16": "h", "uint32": "I", "int32": "i",
             "float32": "f", "float64": "d", "float": "f"}


def as_int(v) -> int:
    if isinstance(v, int):
        return v
    s = str(v).strip()
    return int(s, 16) if s.lower().startswith("0x") else int(float(s))


@dataclass
class HkStructure:
    sid: int
    name: str
    interval_s: float
    params: list[tuple[int, str, float]]      # (param_id, struct format, scale)

    @property
    def data_octets(self) -> int:
        """Octets of the S3.25 data field: SID (u16) + every packed parameter."""
        return 2 + sum(struct.calcsize(">" + f) for _, f, _ in self.params)

    def pack(self, values: dict[int, float]) -> bytes:
        """SID + each value x scale, rounded and saturated to the field (as a flight packer does)."""
        out = struct.pack(">H", self.sid)
        for pid, fmt, scale in self.params:
            v = values.get(pid, 0.0)
            try:
                raw = float(v) * scale
            except (TypeError, ValueError):
                raw = 0.0
            if fmt in ("f", "d"):
                out += struct.pack(">" + fmt, raw)
                continue
            if not math.isfinite(raw):
                raw = 0.0
            lo, hi = _INT_RANGE[fmt]
            out += struct.pack(">" + fmt, max(lo, min(hi, int(round(raw)))))
        return out

    def unpack(self, data: bytes) -> dict[int, float]:
        sid = struct.unpack(">H", data[:2])[0]
        if sid != self.sid:
            raise ValueError(f"SID {sid} is not {self.sid}")
        k, out = 2, {}
        for pid, fmt, scale in self.params:
            n = struct.calcsize(">" + fmt)
            if k + n > len(data):
                raise ValueError(f"SID {self.sid} report truncated at parameter 0x{pid:04X}")
            out[pid] = struct.unpack(">" + fmt, data[k:k + n])[0] / scale
            k += n
        return out


@dataclass
class Database:
    root: Path | None = None
    hk: dict[int, HkStructure] = field(default_factory=dict)
    params_by_id: dict[int, dict] = field(default_factory=dict)
    params_by_name: dict[str, dict] = field(default_factory=dict)
    events: dict[int, dict] = field(default_factory=dict)
    commands: dict[str, dict] = field(default_factory=dict)
    s12: list[dict] = field(default_factory=list)
    provenance: dict[str, str] = field(default_factory=dict)

    def param_id(self, ref) -> int:
        """``"eps.bat_soc"`` or ``0x0101`` or ``"0x0101"`` -> 0x0101."""
        if isinstance(ref, str) and not ref.lower().startswith("0x") and not ref.isdigit():
            p = self.params_by_name.get(ref)
            if p is None:
                raise KeyError(f"parameter {ref!r} is not in telemetry/parameters.yaml")
            return p["id"]
        return as_int(ref)

    def param_name(self, pid: int) -> str:
        p = self.params_by_id.get(pid)
        return p["name"] if p else f"0x{pid:04X}"

    def event_severity(self, eid: int) -> int:
        e = self.events.get(eid)
        return SEVERITY.get(str(e.get("severity", "INFO")).upper(), 1) if e else 1

    def command(self, mnemonic: str) -> dict:
        c = self.commands.get(mnemonic)
        if c is None:
            for cand in self.commands.values():
                if mnemonic in (cand.get("aliases") or []):
                    return cand
            raise KeyError(f"{mnemonic!r} is not in commands/tc_catalog.yaml")
        return c

    def encode_args(self, mnemonic: str, args: dict | None = None) -> tuple[int, int, bytes]:
        """(service, subtype, application data) for a catalogue command and its arguments.

        S8.1 data starts with the func_id octet. Fields are packed big-endian in
        catalogue order from their declared type; a missing field is an error.
        """
        c = self.command(mnemonic)
        args = dict(args or {})
        data = b""
        if c.get("func_id") is not None:
            data += struct.pack(">B", as_int(c["func_id"]))
        for f in c.get("fields") or []:
            name, typ = f["name"], str(f.get("type", "uint8"))
            if name not in args:
                raise ValueError(f"{mnemonic}: argument {name!r} missing")
            fmt = FIELD_FMT.get(typ)
            if fmt is None:
                raise ValueError(f"{mnemonic}: field type {typ!r} not encodable here")
            v = args.pop(name)
            data += struct.pack(">" + fmt, float(v) if fmt in "fd" else as_int(v))
        if args:
            raise ValueError(f"{mnemonic}: unknown arguments {sorted(args)}")
        return int(c["service"]), int(c["subtype"]), data


_CACHE: dict[tuple, Database] = {}


def load(root: str | Path | None = None) -> Database:
    """Load the database from an EOSAT-1 config root (default: the checkout's).

    Loads are cached per root and the modification times of the files read, so a
    changed file is read again."""
    cfg = eosat1.load(root, numbers=None) if root else eosat1.load(numbers=None)
    key = (str(cfg.root),) + tuple((cfg.root / rel).stat().st_mtime_ns for rel in _FILES)
    if key in _CACHE:
        return _CACHE[key]
    db = _load(cfg)
    _CACHE.clear()
    _CACHE[key] = db
    return db


_FILES = ("telemetry/hk_structures.yaml", "telemetry/parameters.yaml", "events/event_catalog.yaml",
          "commands/tc_catalog.yaml", "monitoring/s12_definitions.yaml")


def _load(cfg) -> Database:
    db = Database(root=cfg.root)
    hk = cfg.raw("telemetry/hk_structures.yaml")
    for s in hk.get("structures", []):
        plist = [(as_int(p["param_id"]), str(p["pack_format"]), float(p.get("scale", 1)))
                 for p in s.get("parameters", [])]
        db.hk[int(s["sid"])] = HkStructure(int(s["sid"]), str(s.get("name", "")),
                                           float(s.get("interval_s", 1.0)), plist)
    tm = cfg.raw("telemetry/parameters.yaml")
    for p in (tm["parameters"] if isinstance(tm, dict) else tm):
        rec = dict(p, id=as_int(p["id"]))
        db.params_by_id[rec["id"]] = rec
        db.params_by_name[rec["name"]] = rec
    ev = cfg.raw("events/event_catalog.yaml")
    for e in (ev.get("events", []) if isinstance(ev, dict) else ev):
        db.events[as_int(e["id"])] = dict(e, id=as_int(e["id"]))
    tc = cfg.raw("commands/tc_catalog.yaml")
    for c in tc.get("commands", []):
        db.commands[str(c["name"])] = c
    s12 = cfg.raw("monitoring/s12_definitions.yaml")
    db.s12 = [dict(d, param_id=as_int(d["param_id"])) for d in (s12.get("s12_definitions") or [])]
    for rel in _FILES:
        db.provenance[rel] = cfg.file_sha(rel)
    return db
