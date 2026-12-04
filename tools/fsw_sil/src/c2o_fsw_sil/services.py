"""Application-data codecs of the PUS services in P1 scope, EOSAT-1 wire formats.

Written from ``sim/docs/PUS_SERVICE_REFERENCE.md`` and the catalogues (interface
facts), checked against octets captured on the simulator's TM port:

| Report | Data field |
|---|---|
| TM[1,1], TM[1,7] | request_id u32 = (APID << 14) or seq |
| TM[1,2], TM[1,8] | request_id u32, error code u16, [notice: u8 length + UTF-8, <= 160 octets] |
| TM[1,3] | sequence count u16 (the reference says "request_id(u16)") |
| TM[1,4] | sequence count u16, error code u16, [notice] |
| TM[3,25] | SID u16 + the structure's parameters (``database.HkStructure``) |
| TM[5,s] | subtype = severity 1..4; event ID u16, severity u8, CUC coarse u32, text length u8, ASCII text <= 120 |
| TM[17,2] | empty |
| TM[20,2] | parameter ID u16, validity u8, value float32 |
| TC[3,5/6/27] | SID u16;  TC[3,31] SID u16 + interval float32 |
| TC[5,5/6] | event ID u16 (catalogue fields ``event_id: uint16``) |
| TC[20,1] | parameter ID u16;  TC[20,3] parameter ID u16 + value float32 |
"""
from __future__ import annotations

import struct

from .packets import Packet, request_id

NOTICE_MAX = 160
EVENT_TEXT_MAX = 120

# Failure codes used by the external OBSW (the shared EOSAT-1 vocabulary, PUS_SERVICE_REFERENCE §S1).
ERR = {"unknown_service": 0x0001, "unknown_subtype": 0x0002, "bad_data": 0x0003,
       "unpowered": 0x0004, "mode": 0x0005, "bootloader": 0x0006, "state": 0x0007}
EV_COMMAND_REJECTED = 0x030B


def notice(reason: str) -> bytes:
    if not reason:
        return b""
    raw = reason.encode("utf-8", errors="replace")[:NOTICE_MAX]
    while raw:
        try:
            raw.decode("utf-8")
            break
        except UnicodeDecodeError:
            raw = raw[:-1]
    return struct.pack(">B", len(raw)) + raw if raw else b""


def s1_data(subtype: int, apid: int, seq: int, code: int = 0, reason: str = "",
            step: int = 0) -> bytes:
    rid = request_id(apid, seq)
    if subtype in (1, 7):
        return struct.pack(">I", rid)
    if subtype in (2, 8):
        return struct.pack(">IH", rid, code) + notice(reason)
    if subtype == 3:
        return struct.pack(">H", seq & 0x3FFF)
    if subtype == 4:
        return struct.pack(">HH", seq & 0x3FFF, code) + notice(reason)
    if subtype == 5:
        return struct.pack(">HB", seq & 0x3FFF, step)
    raise ValueError(f"TM[1,{subtype}] not produced by EOSAT-1")


def parse_s1(subtype: int, data: bytes) -> dict:
    out: dict = {"subtype": subtype}
    if subtype in (1, 2, 7, 8) and len(data) >= 4:
        rid = struct.unpack(">I", data[:4])[0]
        out.update(request_id=rid, apid=(rid >> 14) & 0x7FF, seq=rid & 0x3FFF)
        if subtype in (2, 8) and len(data) >= 6:
            out["code"] = struct.unpack(">H", data[4:6])[0]
            out["reason"] = _notice_at(data, 6)
    elif subtype in (3, 4, 5) and len(data) >= 2:
        out["seq"] = struct.unpack(">H", data[:2])[0] & 0x3FFF
        if subtype == 4 and len(data) >= 4:
            out["code"] = struct.unpack(">H", data[2:4])[0]
            out["reason"] = _notice_at(data, 4)
        if subtype == 5 and len(data) >= 3:
            out["step"] = data[2]
    return out


def _notice_at(data: bytes, k: int) -> str:
    if len(data) <= k or data[k] == 0 or len(data) < k + 1 + data[k]:
        return ""
    return data[k + 1:k + 1 + data[k]].decode("utf-8", errors="replace")


def event_data(event_id: int, severity: int, obt: float, text: str = "") -> bytes:
    t = text.encode("ascii", errors="ignore")[:EVENT_TEXT_MAX]
    return struct.pack(">HBIB", event_id, severity, int(obt) & 0xFFFFFFFF, len(t)) + t


def parse_event(data: bytes) -> dict:
    if len(data) < 3:
        return {}
    eid, sev = struct.unpack(">HB", data[:3])
    out = {"event_id": eid, "severity": sev, "coarse": None, "text": ""}
    if len(data) >= 7:
        out["coarse"] = struct.unpack(">I", data[3:7])[0]
    if len(data) >= 8 and len(data) >= 8 + data[7]:
        out["text"] = data[8:8 + data[7]].decode("ascii", errors="replace")
    return out


def param_report(param_id: int, value: float, validity: int = 1) -> bytes:
    return struct.pack(">HBf", param_id, validity, float(value))


def parse_param_report(data: bytes) -> dict:
    if len(data) < 7:
        return {}
    pid, val, v = struct.unpack(">HBf", data[:7])
    return {"param_id": pid, "validity": val, "value": v}


def describe(pk: Packet, db=None) -> dict:
    """A JSON-friendly summary of a packet for logs and test reports."""
    d: dict = {"type": "TC" if pk.is_tc else "TM", "apid": pk.apid, "seq": pk.seq,
               "service": pk.service, "subtype": pk.subtype, "len": len(pk.raw),
               "crc_ok": pk.crc_ok}
    if pk.obt is not None:
        d["obt"] = round(pk.obt, 6)
    s, t, data = pk.service, pk.subtype, pk.data
    try:
        if pk.is_tc:
            if s in (3, 5, 20) and len(data) >= 2:
                key = {3: "sid", 5: "event_id", 20: "param_id"}[s]
                d[key] = struct.unpack(">H", data[:2])[0]
            if s == 20 and t == 3 and len(data) >= 6:
                d["value"] = struct.unpack(">f", data[2:6])[0]
            if s == 8 and data:
                d["func_id"] = data[0]
                d["args_hex"] = data[1:].hex()
        elif s == 1:
            d.update(parse_s1(t, data))
        elif s == 3 and t == 25 and len(data) >= 2:
            d["sid"] = struct.unpack(">H", data[:2])[0]
            if db is not None and d["sid"] in db.hk:
                try:
                    d["values"] = {f"0x{k:04X}": v for k, v in db.hk[d["sid"]].unpack(data).items()}
                except ValueError as e:
                    d["error"] = str(e)
        elif s == 5:
            d.update(parse_event(data))
        elif s == 20 and t == 2:
            d.update(parse_param_report(data))
    except struct.error as e:  # pragma: no cover - defensive
        d["error"] = str(e)
    return d
