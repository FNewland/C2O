"""CCSDS space packets with a PUS secondary header, in two profiles.

Written from the standards and from the EOSAT-1 interface documents, not from
the simulator's code (TOOL_MAP principle 8):

* CCSDS 133.0-B-2 *Space Packet Protocol*: 6-octet primary header (version 0,
  type, secondary-header flag, 11-bit APID, sequence flags, 14-bit count,
  packet data length = octets after the primary header minus 1).
* ECSS-E-ST-70-41C (PUS-C) clauses 7.4.3.1 and 7.4.4.1: TM secondary header
  = PUS version (4 bits, value 2) + spacecraft time reference status (4),
  service type, message subtype, message type counter (16), destination ID
  (16), time; TC secondary header = PUS version (4 bits, value 2) +
  acknowledgement flags (4), service type, message subtype, source ID (16).
  Packet error control: CRC-16, polynomial x^16 + x^12 + x^5 + 1, preset all
  ones (ECSS-E-70-41A Annex A.1; CRC-16/IBM-3740 alias CCITT-FALSE).
* EOSAT-1 as flown by the simulator (``sim/docs/PUS_SERVICE_REFERENCE.md``,
  ``sim/configs/eosat1/mission.yaml`` and the octets on its TM/TC ports): TM
  secondary header of 9 octets = 0x10, service, subtype, CUC coarse (u32) and
  fine (u16, 1/65536 s) since J2000; TC secondary header of 3 octets = 0x20,
  service, subtype. No message counter, destination or source ID.

``Profile`` holds the difference, so one encoder serves both and the
compatibility tests can say field by field where EOSAT-1 departs from PUS-C.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

# --------------------------------------------------------------------------- CRC
_POLY = 0x1021


def _table() -> list[int]:
    out = []
    for b in range(256):
        c = b << 8
        for _ in range(8):
            c = ((c << 1) ^ _POLY) if c & 0x8000 else (c << 1)
        out.append(c & 0xFFFF)
    return out


_CRC_TABLE = _table()


def crc16(data: bytes, preset: int = 0xFFFF) -> int:
    """CRC-16/IBM-3740 (CCITT-FALSE): poly 0x1021, preset 0xFFFF, no reflection, no xor-out."""
    c = preset
    for b in data:
        c = ((c << 8) & 0xFFFF) ^ _CRC_TABLE[((c >> 8) ^ b) & 0xFF]
    return c


# --------------------------------------------------------------------------- CUC
CUC_FINE = 65536


def cuc_pack(seconds: float) -> bytes:
    """6-octet CUC: coarse u32 seconds + fine u16 (1/65536 s), floor semantics."""
    s = float(seconds)
    coarse = int(s // 1)
    fine = int(round((s - coarse) * CUC_FINE))
    if fine >= CUC_FINE:
        coarse, fine = coarse + 1, fine - CUC_FINE
    if not 0 <= coarse <= 0xFFFFFFFF:
        raise ValueError(f"CUC coarse {coarse} outside u32")
    return struct.pack(">IH", coarse, fine)


def cuc_unpack(b: bytes) -> float:
    coarse, fine = struct.unpack(">IH", b[:6])
    return coarse + fine / CUC_FINE


# --------------------------------------------------------------------------- profiles
@dataclass(frozen=True)
class Profile:
    """Secondary-header layout. ``tm_version`` / ``tc_version`` are the 4-bit PUS
    version fields; ``tm_first_octet`` overrides the whole first TM octet (EOSAT-1
    sends 0x10, which PUS-A reads as 'version 1' and PUS-C as 'version 1, status 0')."""
    name: str
    tm_first_octet: int | None
    tm_version: int
    tc_version: int
    tm_counter: bool
    tm_dest_id: bool
    tc_source_id: bool
    time_octets: int = 6          # 6 = CUC 4+2; 0 = no time field (spacepackets' empty stamp)
    tc_ack_default: int = 0x0

    @property
    def tm_sec_len(self) -> int:
        return 3 + (2 if self.tm_counter else 0) + (2 if self.tm_dest_id else 0) + self.time_octets

    @property
    def tc_sec_len(self) -> int:
        return 3 + (2 if self.tc_source_id else 0)


EOSAT1 = Profile("eosat1", tm_first_octet=0x10, tm_version=1, tc_version=2, tm_counter=False,
                 tm_dest_id=False, tc_source_id=False, time_octets=6, tc_ack_default=0x0)
PUSC = Profile("pus-c", tm_first_octet=None, tm_version=2, tc_version=2, tm_counter=True,
               tm_dest_id=True, tc_source_id=True, time_octets=6, tc_ack_default=0xF)
PUSC_NOTIME = Profile("pus-c-notime", tm_first_octet=None, tm_version=2, tc_version=2,
                      tm_counter=True, tm_dest_id=True, tc_source_id=True, time_octets=0,
                      tc_ack_default=0xF)
PROFILES = {p.name: p for p in (EOSAT1, PUSC, PUSC_NOTIME)}


def profile(name_or_profile) -> Profile:
    if isinstance(name_or_profile, Profile):
        return name_or_profile
    try:
        return PROFILES[str(name_or_profile)]
    except KeyError:
        raise ValueError(f"unknown profile {name_or_profile!r}; one of {sorted(PROFILES)}") from None


TM, TC = 0, 1


def request_id(apid: int, seq: int) -> int:
    """EOSAT-1 32-bit request identifier: (APID & 0x7FF) << 14 | (seq & 0x3FFF)."""
    return ((apid & 0x7FF) << 14) | (seq & 0x3FFF)


def _primary(ptype: int, apid: int, seq: int, data_len: int, seq_flags: int = 3,
             sec_hdr: int = 1) -> bytes:
    if not 0 <= apid <= 0x7FF:
        raise ValueError("APID is 11 bits")
    if not 1 <= data_len <= 65536:
        raise ValueError("packet data field must be 1..65536 octets")
    w0 = (0 << 13) | (ptype << 12) | (sec_hdr << 11) | apid
    w1 = ((seq_flags & 3) << 14) | (seq & 0x3FFF)
    return struct.pack(">HHH", w0, w1, data_len - 1)


def build_tc(apid: int, service: int, subtype: int, data: bytes = b"", seq: int = 0,
             prof: Profile | str = EOSAT1, ack: int | None = None, source_id: int = 0) -> bytes:
    p = profile(prof)
    ackf = p.tc_ack_default if ack is None else ack
    sec = bytes([((p.tc_version & 0xF) << 4) | (ackf & 0xF), service & 0xFF, subtype & 0xFF])
    if p.tc_source_id:
        sec += struct.pack(">H", source_id & 0xFFFF)
    body = sec + bytes(data)
    pkt = _primary(TC, apid, seq, len(body) + 2) + body
    return pkt + struct.pack(">H", crc16(pkt))


def build_tm(apid: int, service: int, subtype: int, data: bytes = b"", seq: int = 0,
             obt: float | None = 0.0, prof: Profile | str = EOSAT1, counter: int = 0,
             dest_id: int = 0, time_ref_status: int = 0, seq_flags: int = 3) -> bytes:
    p = profile(prof)
    first = p.tm_first_octet if p.tm_first_octet is not None else (
        ((p.tm_version & 0xF) << 4) | (time_ref_status & 0xF))
    sec = bytes([first, service & 0xFF, subtype & 0xFF])
    if p.tm_counter:
        sec += struct.pack(">H", counter & 0xFFFF)
    if p.tm_dest_id:
        sec += struct.pack(">H", dest_id & 0xFFFF)
    if p.time_octets == 6:
        sec += cuc_pack(obt or 0.0)
    elif p.time_octets:
        raise ValueError("only 6-octet CUC or no time field are supported")
    body = sec + bytes(data)
    pkt = _primary(TM, apid, seq, len(body) + 2, seq_flags) + body
    return pkt + struct.pack(">H", crc16(pkt))


@dataclass
class Packet:
    raw: bytes
    version: int
    ptype: int
    sec_hdr: int
    apid: int
    seq_flags: int
    seq: int
    data_len_field: int
    service: int | None = None
    subtype: int | None = None
    pus_version: int | None = None
    flags: int | None = None          # TC ack flags, or TM time reference status
    first_octet: int | None = None
    counter: int | None = None
    dest_id: int | None = None
    source_id: int | None = None
    obt: float | None = None
    data: bytes = b""
    crc: int = 0
    crc_ok: bool = False
    problems: list[str] = field(default_factory=list)

    @property
    def is_tc(self) -> bool:
        return self.ptype == TC

    @property
    def request_id(self) -> int:
        return request_id(self.apid, self.seq)

    def key(self) -> tuple:
        return (self.service, self.subtype)


def parse(raw: bytes, prof: Profile | str = EOSAT1) -> Packet:
    """Parse one packet. Raises ``ValueError`` when the octets cannot be a packet;
    consistency problems (CRC, length, version) go into ``Packet.problems``."""
    p = profile(prof)
    raw = bytes(raw)
    if len(raw) < 8:
        raise ValueError(f"packet too short ({len(raw)} octets)")
    w0, w1, dl = struct.unpack(">HHH", raw[:6])
    pk = Packet(raw=raw, version=w0 >> 13, ptype=(w0 >> 12) & 1, sec_hdr=(w0 >> 11) & 1,
                apid=w0 & 0x7FF, seq_flags=w1 >> 14, seq=w1 & 0x3FFF, data_len_field=dl)
    total = 6 + dl + 1
    if len(raw) < total:
        raise ValueError(f"packet shorter ({len(raw)}) than its length field says ({total})")
    if len(raw) > total:
        pk.problems.append(f"{len(raw) - total} trailing octets after the packet")
        raw = raw[:total]
        pk.raw = raw
    pk.crc = struct.unpack(">H", raw[-2:])[0]
    pk.crc_ok = crc16(raw[:-2]) == pk.crc
    if not pk.crc_ok:
        pk.problems.append("CRC mismatch")
    if pk.version != 0:
        pk.problems.append(f"packet version {pk.version}, CCSDS 133.0-B-2 requires 0")
    if pk.apid == 0x7FF:
        pk.problems.append("APID 0x7FF is the idle packet")
    body = raw[6:-2]
    if not pk.sec_hdr:
        pk.data = body
        return pk
    if pk.ptype == TC:
        n = p.tc_sec_len
        if len(body) < n:
            raise ValueError("TC shorter than its secondary header")
        pk.first_octet = body[0]
        pk.pus_version, pk.flags = body[0] >> 4, body[0] & 0xF
        pk.service, pk.subtype = body[1], body[2]
        if p.tc_source_id:
            pk.source_id = struct.unpack(">H", body[3:5])[0]
        pk.data = body[n:]
        if pk.pus_version != p.tc_version:
            pk.problems.append(f"TC PUS version {pk.pus_version}, profile {p.name} expects {p.tc_version}")
    else:
        n = p.tm_sec_len
        if len(body) < n:
            raise ValueError("TM shorter than its secondary header")
        pk.first_octet = body[0]
        pk.pus_version, pk.flags = body[0] >> 4, body[0] & 0xF
        pk.service, pk.subtype = body[1], body[2]
        k = 3
        if p.tm_counter:
            pk.counter = struct.unpack(">H", body[k:k + 2])[0]
            k += 2
        if p.tm_dest_id:
            pk.dest_id = struct.unpack(">H", body[k:k + 2])[0]
            k += 2
        if p.time_octets:
            pk.obt = cuc_unpack(body[k:k + 6])
            k += 6
        pk.data = body[k:]
        want = p.tm_first_octet
        if want is not None and pk.first_octet != want:
            pk.problems.append(f"TM first octet 0x{pk.first_octet:02X}, profile {p.name} expects 0x{want:02X}")
        if want is None and pk.pus_version != p.tm_version:
            pk.problems.append(f"TM PUS version {pk.pus_version}, profile {p.name} expects {p.tm_version}")
    return pk


def hexs(b: bytes) -> str:
    """Octets as upper-case hex pairs separated by spaces (the S7 NUMBERS form)."""
    return " ".join(f"{x:02X}" for x in bytes(b))
