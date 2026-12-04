"""Functions the benchmark files call (``method: c2o_fsw_sil.benchfns:<name>``).

Each takes plain inputs from ``benchmarks/<case>.yaml`` and returns one number, so
``c2o_core.bench`` can compare it with the published value.
"""
from __future__ import annotations

from functools import lru_cache

from . import packets as P


@lru_cache(maxsize=1)
def _db():
    from .database import load
    return load()


def crc16_hex(data_hex: str) -> float:
    return float(P.crc16(bytes.fromhex(data_hex)))


def crc16_ascii(text: str) -> float:
    return float(P.crc16(text.encode("ascii")))


def tc_crc(apid: int, service: int, subtype: int, seq: int = 0, profile: str = "eosat1",
           data_hex: str = "", ack: int | None = None) -> float:
    pkt = P.build_tc(apid, service, subtype, bytes.fromhex(data_hex), seq=seq, prof=profile, ack=ack)
    return float(int.from_bytes(pkt[-2:], "big"))


def tc_octets(apid: int, service: int, subtype: int, seq: int = 0, profile: str = "eosat1",
              data_hex: str = "") -> float:
    return float(len(P.build_tc(apid, service, subtype, bytes.fromhex(data_hex), seq=seq, prof=profile)))


def tm_crc(apid: int, service: int, subtype: int, seq: int = 0, profile: str = "eosat1",
           data_hex: str = "", obt: float = 0.0) -> float:
    pkt = P.build_tm(apid, service, subtype, bytes.fromhex(data_hex), seq=seq, obt=obt, prof=profile)
    return float(int.from_bytes(pkt[-2:], "big"))


def _hk_packet(sid: int, values: dict, apid: int, seq: int, obt: float, profile: str) -> bytes:
    db = _db()
    vals = {int(k, 16) if isinstance(k, str) else int(k): float(v) for k, v in (values or {}).items()}
    return P.build_tm(apid, 3, 25, db.hk[int(sid)].pack(vals), seq=seq, obt=obt, prof=profile)


def hk_crc(sid: int, values: dict | None = None, apid: int = 1, seq: int = 0, obt: float = 0.0,
           profile: str = "eosat1") -> float:
    return float(int.from_bytes(_hk_packet(sid, values or {}, apid, seq, obt, profile)[-2:], "big"))


def hk_octets(sid: int, profile: str = "eosat1") -> float:
    return float(len(_hk_packet(sid, {}, 1, 0, 0.0, profile)))


def hk_rate_bps(sid: int, profile: str = "eosat1") -> float:
    db = _db()
    return hk_octets(sid, profile) * 8.0 / db.hk[int(sid)].interval_s
