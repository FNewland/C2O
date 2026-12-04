"""A minimal external on-board software (OBSW) for EOSAT-1: the P1 stand-in.

It is the flight-software side of the SIL interface, kept free of I/O so that it
is deterministic and testable without the simulator: every call takes the
on-board time (OBT, seconds since J2000 on the CUC scale) explicitly.

Services (EOSAT-1 wire formats, ``services.py``):

* S1  request verification: TM[1,1] acceptance, TM[1,3] start, TM[1,7] completion,
      TM[1,2] / TM[1,8] failures with the failure notice, plus the
      COMMAND_REJECTED event 0x030B, in the order the simulator's model uses.
* S3  housekeeping for the SIDs it owns (EPS SID 1 in the EOSAT-1 example):
      periodic TM[3,25] on OBT, TC[3,5] enable, TC[3,6] disable, TC[3,27] one-shot,
      TC[3,31] interval.
* S5  event reporting for the events it owns: TC[5,5] / TC[5,6] per event ID,
      TM[5,severity] reports.
* S17 connection test: TC[17,1] -> TM[17,2] (empty data field).
* S20 parameter management for owned parameters: TC[20,1] -> TM[20,2]; TC[20,3]
      on a declared settable parameter (range-checked; the new value is also
      written to the simulator as an actuator command); a measured value is refused.
* FDIR for one subsystem: S12-style limit monitors with a repetition count on the
      sensor values, an S5 event on each transition out of limits, and S19-style
      actions that send a function command to the simulator (an actuator).

What it owns is configuration (``ObswConfig``, case schema ``c2o.fsw_sil.obsw/1``);
``owns(packet)`` is the routing rule the runtime uses to decide which telecommands
the OBSW executes and which go on to the simulator's own on-board model.
"""
from __future__ import annotations

import math
import re
import struct
from dataclasses import dataclass, field
from typing import Any

from . import packets as P
from . import services as S
from .database import Database, as_int

TOOL_EVENT_PREFIX = "FSW"


@dataclass
class SensorFrame:
    """Sensor values for one acquisition: OBT and {param_id: engineering value}."""
    obt: float
    values: dict[int, float]
    source: str = ""


@dataclass
class ActuatorCommand:
    """A command from the OBSW to the simulator's equipment models (S8.1 function or S20.3 write)."""
    service: int
    subtype: int
    data: bytes
    label: str = ""
    obt: float = 0.0


@dataclass
class Monitor:
    param_id: int
    low: float | None = None
    high: float | None = None
    event: int = 0
    repetition: int = 1
    name: str = ""
    source: str = ""
    # state
    count: int = 0
    out: bool = False

    def check(self, v: float) -> str | None:
        """Update with one sample. Returns 'low'/'high' on the transition out of limits."""
        side = None
        if self.low is not None and v < self.low:
            side = "low"
        elif self.high is not None and v > self.high:
            side = "high"
        if side is None:
            self.count, self.out = 0, False
            return None
        self.count += 1
        if not self.out and self.count >= self.repetition:
            self.out = True
            return side
        return None


@dataclass
class Action:
    on_event: int
    mnemonic: str
    args: dict = field(default_factory=dict)
    reason: str = ""


def _ranges(items) -> list[tuple[int, int]]:
    out = []
    for it in items or []:
        s = str(it)
        m = re.match(r"^\s*(0x[0-9A-Fa-f]+|\d+)\s*-\s*(0x[0-9A-Fa-f]+|\d+)\s*$", s)
        if m:
            out.append((as_int(m.group(1)), as_int(m.group(2))))
        else:
            v = as_int(it)
            out.append((v, v))
    return out


@dataclass
class ObswConfig:
    name: str = "external OBSW"
    apid: int = 1
    profile: str = "eosat1"
    subsystem: str = "eps"
    hk: dict[int, dict] = field(default_factory=dict)         # sid -> {enabled, interval_s}
    events_owned: list[tuple[int, int]] = field(default_factory=list)
    settable: dict[int, tuple[float | None, float | None, float | None]] = field(default_factory=dict)
    monitors: list[Monitor] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)
    internal_seq_start: int = 0x3F00
    sensor_sids: list[int] = field(default_factory=list)      # proxy mode: HK SIDs read as sensor data

    KEYS = {"schema", "name", "apid", "profile", "subsystem", "hk", "events", "parameters", "monitors",
            "actions", "internal_seq", "sensor_sids", "source", "note"}

    @classmethod
    def from_dict(cls, d: dict, db: Database) -> "ObswConfig":
        from ._core import units
        unknown = set(d) - cls.KEYS - {"_provenance"}
        if unknown:
            raise ValueError(f"OBSW config: unknown keys {sorted(unknown)}")
        c = cls(name=str(d.get("name", "external OBSW")), apid=int(d.get("apid", 1)),
                profile=str(d.get("profile", "eosat1")), subsystem=str(d.get("subsystem", "eps")))
        P.profile(c.profile)
        for h in d.get("hk", []):
            sid = int(h["sid"])
            if sid not in db.hk:
                raise ValueError(f"OBSW config: SID {sid} is not in hk_structures.yaml")
            iv = h.get("interval", db.hk[sid].interval_s)
            iv = units.parse(iv, "time") if isinstance(iv, str) else float(iv)
            c.hk[sid] = {"enabled": bool(h.get("enabled", True)), "interval_s": iv}
        ev = d.get("events") or {}
        c.events_owned = _ranges(ev.get("owned", []))
        prm = d.get("parameters") or {}
        for s in prm.get("settable", []):
            pid = db.param_id(s["id"])
            init = s.get("initial")
            c.settable[pid] = (s.get("min"), s.get("max"), None if init is None else float(init))
        for m in d.get("monitors", []):
            pid = db.param_id(m["param"])
            if m.get("event") is not None and as_int(m["event"]) not in db.events:
                raise ValueError(f"OBSW config: event {m['event']} is not in event_catalog.yaml")
            c.monitors.append(Monitor(param_id=pid, low=m.get("low"), high=m.get("high"),
                                      event=as_int(m.get("event", 0)), repetition=int(m.get("repetition", 1)),
                                      name=str(m.get("name", "")), source=str(m.get("source", ""))))
        for a in d.get("actions", []):
            db.command(a["tc"])
            c.actions.append(Action(on_event=as_int(a["on_event"]), mnemonic=str(a["tc"]),
                                    args=dict(a.get("args") or {}), reason=str(a.get("reason", ""))))
        c.internal_seq_start = as_int((d.get("internal_seq") or {}).get("start", 0x3F00))
        c.sensor_sids = [int(x) for x in d.get("sensor_sids", list(c.hk))]
        return c

    def owns_event(self, eid: int) -> bool:
        return any(lo <= eid <= hi for lo, hi in self.events_owned)


class Obsw:
    """The external OBSW state machine. Feed it telecommands, sensor frames and time;
    it returns TM packets and queues actuator commands."""

    def __init__(self, cfg: ObswConfig, db: Database):
        self.cfg, self.db = cfg, db
        self.prof = P.profile(cfg.profile)
        self.values: dict[int, float] = {}
        self.held: dict[int, float] = {pid: v[2] for pid, v in cfg.settable.items() if v[2] is not None}
        self.hk_enabled = {sid: h["enabled"] for sid, h in cfg.hk.items()}
        self.hk_interval = {sid: h["interval_s"] for sid, h in cfg.hk.items()}
        self.hk_next: dict[int, float | None] = {sid: None for sid in cfg.hk}
        self.events_disabled: set[int] = set()
        self.reported_params = {pid for sid in cfg.hk for pid, _, _ in db.hk[sid].params} | set(cfg.settable)
        self.seq = 0
        self.obt = 0.0
        self.have_sensors = False
        self.actuator_out: list[ActuatorCommand] = []
        self.counters = {"tc_received": 0, "tc_accepted": 0, "tc_rejected": 0, "tc_completed": 0,
                         "tc_failed": 0, "tm_generated": 0, "hk_reports": 0, "events": 0,
                         "events_suppressed": 0, "sensor_frames": 0, "actuator_commands": 0}
        self.event_log: list[dict] = []

    # ------------------------------------------------------------------ helpers
    def _tm(self, service: int, subtype: int, data: bytes, obt: float | None = None) -> bytes:
        self.seq = (self.seq + 1) & 0x3FFF
        self.counters["tm_generated"] += 1
        return P.build_tm(self.cfg.apid, service, subtype, data, seq=self.seq,
                          obt=self.obt if obt is None else obt, prof=self.prof)

    def _s1(self, sub: int, pk: P.Packet, code: int = 0, reason: str = "") -> bytes:
        return self._tm(1, sub, S.s1_data(sub, pk.apid, pk.seq, code, reason))

    def event(self, eid: int, text: str = "") -> list[bytes]:
        self.counters["events"] += 1
        rec = {"obt": round(self.obt, 3), "event_id": eid, "text": text,
               "name": self.db.events.get(eid, {}).get("name", "")}
        if eid in self.events_disabled:
            self.counters["events_suppressed"] += 1
            rec["suppressed"] = True
            self.event_log.append(rec)
            return []
        self.event_log.append(rec)
        sev = self.db.event_severity(eid)
        out = [self._tm(5, sev, S.event_data(eid, sev, self.obt, text))]
        for a in self.cfg.actions:
            if a.on_event == eid:
                svc, sub, data = self.db.encode_args(a.mnemonic, a.args)
                self.actuator_out.append(ActuatorCommand(svc, sub, data, f"{a.mnemonic} ({a.reason})", self.obt))
                self.counters["actuator_commands"] += 1
        return out

    def value(self, pid: int) -> float | None:
        if pid in self.held:
            return self.held[pid]
        return self.values.get(pid)

    def take_actuator(self) -> list[ActuatorCommand]:
        out, self.actuator_out = self.actuator_out, []
        return out

    # ------------------------------------------------------------------ routing
    def owns(self, pk: P.Packet) -> bool:
        """True when this OBSW executes the telecommand (the rest goes to the simulator)."""
        if not pk.is_tc or pk.service is None:
            return False
        s, t, d = pk.service, pk.subtype, pk.data
        if s == 17:
            return True
        if len(d) < 2:
            return False
        ident = struct.unpack(">H", d[:2])[0]
        if s == 3 and t in (5, 6, 27, 31):
            return ident in self.cfg.hk
        if s == 5 and t in (5, 6):
            return self.cfg.owns_event(ident)
        if s == 20 and t in (1, 3):
            return ident in self.reported_params
        return False

    # ------------------------------------------------------------------ inputs
    def on_sensors(self, frame: SensorFrame) -> list[bytes]:
        """New sensor values: update the parameter table, run the monitors, start HK timers."""
        self.counters["sensor_frames"] += 1
        self.obt = max(self.obt, frame.obt)
        self.values.update(frame.values)
        if not self.have_sensors:
            self.have_sensors = True
            for sid in self.hk_next:
                self.hk_next[sid] = self.obt
        out: list[bytes] = []
        for m in self.cfg.monitors:
            v = self.value(m.param_id)
            if v is None or not math.isfinite(v):
                continue
            side = m.check(v)
            if side and m.event:
                lim = m.low if side == "low" else m.high
                text = (f"{TOOL_EVENT_PREFIX} {self.db.param_name(m.param_id)} {v:.2f} "
                        f"{'below' if side == 'low' else 'above'} {lim:g}")
                out += self.event(m.event, text)
        return out

    def tick(self, obt: float) -> list[bytes]:
        """Advance OBT and emit the periodic housekeeping that is due."""
        self.obt = max(self.obt, obt)
        out: list[bytes] = []
        if not self.have_sensors:
            return out
        for sid, due in self.hk_next.items():
            if not self.hk_enabled.get(sid) or due is None:
                continue
            if self.obt + 1e-9 >= due:
                out.append(self.hk_report(sid))
                iv = self.hk_interval[sid]
                nxt = due + iv
                self.hk_next[sid] = nxt if nxt > self.obt else self.obt + iv
        return out

    def hk_report(self, sid: int) -> bytes:
        vals = {pid: v for pid in (p for p, _, _ in self.db.hk[sid].params)
                if (v := self.value(pid)) is not None}
        self.counters["hk_reports"] += 1
        return self._tm(3, 25, self.db.hk[sid].pack(vals))

    def reject(self, raw: bytes, code: int, reason: str, obt: float | None = None) -> list[bytes]:
        """Acceptance failure for a telecommand this OBSW cannot accept (bad CRC, short packet)."""
        if obt is not None:
            self.obt = max(self.obt, obt)
        self.counters["tc_received"] += 1
        self.counters["tc_rejected"] += 1
        try:
            pk = P.parse(raw, self.prof)
            ident = f"S{pk.service}.{pk.subtype}"
        except ValueError:
            return []
        out = [self._s1(2, pk, code, reason)]
        out += self.event(S.EV_COMMAND_REJECTED, f"{ident} rejected at acceptance, err 0x{code:04X}: {reason}")
        return out

    def handle_tc(self, raw: bytes, obt: float | None = None) -> list[bytes]:
        """Execute one telecommand this OBSW owns. Returns the TM it causes, in order."""
        if obt is not None:
            self.obt = max(self.obt, obt)
        pk = P.parse(raw, self.prof)
        if not pk.crc_ok:
            return self.reject(raw, S.ERR["bad_data"], "TC packet error control (CRC) mismatch")
        self.counters["tc_received"] += 1
        s, t, d = pk.service, pk.subtype, pk.data
        need = {(3, 5): 2, (3, 6): 2, (3, 27): 2, (3, 31): 6, (5, 5): 2, (5, 6): 2,
                (17, 1): 0, (20, 1): 2, (20, 3): 6}
        if (s, t) not in need:
            code = S.ERR["unknown_service"] if s not in (3, 5, 17, 20) else S.ERR["unknown_subtype"]
            return self._refuse(pk, code, f"S{s}.{t} is not implemented by this on-board software")
        if len(d) < need[(s, t)]:
            return self._refuse(pk, S.ERR["bad_data"],
                                f"S{s}.{t}: application data field is too short ({len(d)} octets)")
        out = [self._s1(1, pk)]
        self.counters["tc_accepted"] += 1
        out.append(self._s1(3, pk))
        reports, code, reason = self._execute(s, t, d)
        out += reports
        if code:
            self.counters["tc_failed"] += 1
            out.append(self._s1(8, pk, code, reason))
            out += self.event(S.EV_COMMAND_REJECTED,
                              f"S{s}.{t} rejected at execution, err 0x{code:04X}: {reason}")
        else:
            self.counters["tc_completed"] += 1
            out.append(self._s1(7, pk))
        return out

    def _refuse(self, pk: P.Packet, code: int, reason: str) -> list[bytes]:
        self.counters["tc_rejected"] += 1
        return [self._s1(2, pk, code, reason)] + self.event(
            S.EV_COMMAND_REJECTED, f"S{pk.service}.{pk.subtype} rejected at acceptance, err 0x{code:04X}: {reason}")

    def _execute(self, s: int, t: int, d: bytes) -> tuple[list[bytes], int, str]:
        if s == 17:
            return [self._tm(17, 2, b"")], 0, ""
        ident = struct.unpack(">H", d[:2])[0]
        if s == 3:
            if ident not in self.cfg.hk:
                return [], S.ERR["bad_data"], f"SID {ident} is not owned by this on-board software"
            if t == 27:
                if not self.have_sensors:
                    return [], S.ERR["state"], f"SID {ident}: no sensor data acquired yet"
                return [self.hk_report(ident)], 0, ""
            if t == 5:
                self.hk_enabled[ident] = True
                if self.hk_next.get(ident) is None and self.have_sensors:
                    self.hk_next[ident] = self.obt
                return [], 0, ""
            if t == 6:
                self.hk_enabled[ident] = False
                return [], 0, ""
            iv = struct.unpack(">f", d[2:6])[0]
            if not math.isfinite(iv) or iv <= 0 or iv > 3600:
                return [], S.ERR["bad_data"], f"HK interval {iv:g} s outside (0, 3600] s"
            self.hk_interval[ident] = max(1.0, iv)
            return [], 0, ""
        if s == 5:
            if not self.cfg.owns_event(ident):
                return [], S.ERR["bad_data"], f"event 0x{ident:04X} is not owned by this on-board software"
            (self.events_disabled.discard if t == 5 else self.events_disabled.add)(ident)
            return [], 0, ""
        # s == 20
        if ident not in self.reported_params:
            return [], S.ERR["bad_data"], f"parameter 0x{ident:04X} is not owned by this on-board software"
        if t == 1:
            v = self.value(ident)
            return [self._tm(20, 2, S.param_report(ident, 0.0 if v is None else v, 0 if v is None else 1))], 0, ""
        val = struct.unpack(">f", d[2:6])[0]
        if ident not in self.cfg.settable:
            return [], S.ERR["state"], (f"parameter 0x{ident:04X} {self.db.param_name(ident)} is a measured "
                                        "value and cannot be set")
        lo, hi, _ = self.cfg.settable[ident]
        if not math.isfinite(val) or (lo is not None and val < lo) or (hi is not None and val > hi):
            return [], S.ERR["bad_data"], f"value {val:g} outside [{lo}, {hi}] for 0x{ident:04X}"
        self.held[ident] = val
        self.actuator_out.append(ActuatorCommand(20, 3, struct.pack(">Hf", ident, val),
                                                 f"write 0x{ident:04X} = {val:g}", self.obt))
        self.counters["actuator_commands"] += 1
        return [], 0, ""

    def status(self) -> dict[str, Any]:
        return {"name": self.cfg.name, "obt": self.obt, "counters": dict(self.counters),
                "hk_enabled": dict(self.hk_enabled), "hk_interval_s": dict(self.hk_interval),
                "events_disabled": sorted(self.events_disabled), "held": dict(self.held)}
