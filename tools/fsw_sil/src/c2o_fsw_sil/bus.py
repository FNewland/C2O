"""The SIL I/O boundary between the simulator and the external OBSW.

Two transports carry the same three things (sensor values in, actuator commands
out, on-board time):

``tm`` (no simulator change, "proxy" mode)
    The OBSW reads the simulator's own housekeeping packets for the SIDs it owns
    as its sensor acquisition, and sends actuator commands as ordinary
    telecommands (S8.1 functions, S20.3 writes) on the simulator's TC port with
    sequence counts from a reserved range, whose S1 reports it consumes. Values
    arrive quantised by the HK scaling and only while the simulated downlink is
    up; this is the price of needing no patch.

``bus`` (the proposed simulator patch, "replace" mode, ``sim_patch/``)
    Newline-delimited JSON on one TCP connection, schema ``c2o.fsw_sil.bus/1``.
    The simulator listens; the OBSW connects.

    simulator -> OBSW
      {"type": "hello", "schema": "c2o.fsw_sil.bus/1", "sim": {...}, "obt": s, "speed": x}
      {"type": "sensors", "obt": s, "tick": n, "params": {"256": 32.1, ...}}   every tick
      {"type": "tc", "hex": "..."}            every telecommand that passed the uplink gate
      {"type": "ack", "ref": "...", "ok": true, "reason": ""}
    OBSW -> simulator
      {"type": "hello", "schema": "c2o.fsw_sil.bus/1", "obsw": name,
       "suppress": {"sids": [1], "events": [[256, 319]]}}
      {"type": "tm", "hex": "..."}            OBSW telemetry, into the simulator's TM path
                                              (downlink gate, VC0, S15 stores)
      {"type": "dispatch", "hex": "..."}      a telecommand the OBSW does not own: the
                                              simulator's own on-board model executes it
      {"type": "actuate", "ref": "...", "service": 8, "subtype": 1, "data_hex": "1406"}
                                              equipment command, executed without S1 reports

    Full-precision values (float), OBT from the simulator's OBC clock, and the
    simulator's uplink and downlink gates stay in force.
"""
from __future__ import annotations

import json
import struct
from typing import Any

from . import packets as P
from .database import Database
from .obsw import ActuatorCommand, SensorFrame

SCHEMA = "c2o.fsw_sil.bus/1"


class HkSensorDecoder:
    """Proxy-mode sensor acquisition: decode the simulator's TM[3,25] for chosen SIDs."""

    def __init__(self, db: Database, sids, apid: int | None = None):
        self.db, self.sids, self.apid = db, set(int(s) for s in sids), apid
        self.frames = 0
        self.errors = 0

    def sid_of(self, pk: P.Packet) -> int | None:
        if pk.is_tc or pk.service != 3 or pk.subtype != 25 or len(pk.data) < 2:
            return None
        return struct.unpack(">H", pk.data[:2])[0]

    def decode(self, pk: P.Packet) -> SensorFrame | None:
        sid = self.sid_of(pk)
        if sid not in self.sids or sid not in self.db.hk:
            return None
        if self.apid is not None and pk.apid != self.apid:
            return None
        try:
            vals = self.db.hk[sid].unpack(pk.data)
        except ValueError:
            self.errors += 1
            return None
        self.frames += 1
        return SensorFrame(obt=pk.obt or 0.0, values=vals, source=f"hk-sid{sid}")


def actuator_tc(cmd: ActuatorCommand, apid: int, seq: int, prof="eosat1") -> bytes:
    """Proxy mode: an actuator command as a telecommand to the simulator."""
    return P.build_tc(apid, cmd.service, cmd.subtype, cmd.data, seq=seq, prof=prof)


# ---------------------------------------------------------------- JSON-lines messages
def encode(msg: dict[str, Any]) -> bytes:
    return (json.dumps(msg, separators=(",", ":")) + "\n").encode("utf-8")


def decode(line: bytes | str) -> dict[str, Any]:
    msg = json.loads(line)
    if not isinstance(msg, dict) or "type" not in msg:
        raise ValueError("bus message must be an object with a 'type'")
    return msg


def hello_obsw(name: str, sids, event_ranges) -> dict:
    return {"type": "hello", "schema": SCHEMA, "obsw": name,
            "suppress": {"sids": sorted(int(s) for s in sids),
                         "events": [[int(a), int(b)] for a, b in event_ranges]}}


def sensors_from_msg(msg: dict) -> SensorFrame:
    return SensorFrame(obt=float(msg["obt"]),
                       values={int(k): float(v) for k, v in (msg.get("params") or {}).items()
                               if isinstance(v, (int, float))},
                       source="bus")


def actuate_msg(cmd: ActuatorCommand, ref: str) -> dict:
    return {"type": "actuate", "ref": ref, "service": cmd.service, "subtype": cmd.subtype,
            "data_hex": cmd.data.hex(), "label": cmd.label}
