"""PUS compatibility: where the EOSAT-1 wire dialect departs from PUS-C, checks of
packets against the CCSDS and profile rules, and a cross-check with an independent
open codec (``spacepackets``, Apache-2.0, optional).

The findings table is the reference the tests and VALIDATION.md quote. Each row
names its evidence: ``static`` (read from the interface documents and the
standard), ``wire`` (seen in octets captured from the simulator's TM port), or a
probe step of ``examples/eosat1/sil_pus_probes.yaml`` run against the simulator's
own on-board model.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

from . import packets as P


@dataclass(frozen=True)
class Finding:
    id: str
    item: str
    eosat1: str
    pus_c: str
    effect: str
    evidence: str
    severity: str        # deviation (wire dialect), defect (behaviour), doc (documentation)


FINDINGS: list[Finding] = [
    Finding("PUS-01", "TM secondary header, first octet",
            "0x10 on every TM packet: PUS version field 1 (the PUS-A layout: spare, version 1, spare); "
            "mission.yaml declares pus_version: 2",
            "TM packet PUS version number 2 (ECSS-E-ST-70-41C 7.4.3.1c), so 0x2s with s the time reference status",
            "a PUS-C ground segment rejects or misreads every EOSAT-1 TM packet", "wire", "deviation"),
    Finding("PUS-02", "TM secondary header, message type counter and destination ID",
            "absent (9-octet secondary header: 3 + CUC 6)",
            "message type counter and destination ID present (7.4.3.1h, i); TM[1,x] destination = TC source ID (8.1.1b)",
            "4 more octets per TM packet under PUS-C; verification reports cannot be routed to a source", "wire",
            "deviation"),
    Finding("PUS-03", "TC secondary header, source ID", "absent (3-octet secondary header)",
            "source ID present (7.4.4.1f)", "2 more octets per TC under PUS-C", "wire", "deviation"),
    Finding("PUS-04", "TC acknowledgement flags",
            "sent as 0000 (no success reports requested); the simulator sends TM[1,1], [1,3] and [1,7] regardless",
            "each flag requests one success report (7.4.4.1d)",
            "the flags carry no meaning on EOSAT-1; the OBSW follows the simulator (always reports)", "wire",
            "deviation"),
    Finding("PUS-05", "Request identifier in TM[1,x]",
            "TM[1,1/2/7/8]: 32-bit (APID << 14 | seq); TM[1,3/4/5]: 16-bit sequence count only",
            "one request ID layout for every TM[1,x] (packet version, type, flag, APID, sequence flags and count)",
            "two decoders needed; TM[1,3] cannot tell two APIDs apart", "static", "deviation"),
    Finding("PUS-06", "TM[20,2] data field",
            "parameter ID u16, validity u8, value float32 (7 octets) on the wire",
            "sim/docs/PUS_SERVICE_REFERENCE.md S20 table says parameter ID + value (6 octets)",
            "a ground decoder written from the reference reads a wrong value", "wire", "doc"),
    Finding("PUS-07", "TC[5,5] / TC[5,6] effect",
            "tc_catalog.yaml and the reference declare event_id uint16; the simulator's model stores the first "
            "octet as an event *type* in a set that nothing on the emission path reads: TM[1,7] is returned and "
            "the event is still reported",
            "TC[5,5]/[5,6] enable or disable the generation of the named event definitions "
            "(ECSS-E-ST-70-41C ST[05]; clause to confirm)",
            "event reporting cannot be disabled from the ground (PUS_SERVICE_REFERENCE §S1 relies on TC(5,6) "
            "to silence 0x030B)", "probe P3", "defect"),
    Finding("PUS-08", "TC packet error control at acceptance",
            "the simulator's model executes a telecommand whose CRC does not match (TM[1,1], [1,3], [1,7])",
            "packet error control checked before acceptance, failure reported by TM[1,2] (ST[01] acceptance; clause to confirm)",
            "a corrupted command can execute", "probe P1", "defect"),
    Finding("PUS-09", "TC[3,31] interval range",
            "an interval of 5000 s is accepted (TM[1,7]); reference says valid range 1-3600 s",
            "a request with an invalid argument fails verification (ST[01]; clause to confirm)",
            "a typing error silences the HK structure for that long (SID 1 at 5000 s: 83 min without EPS HK)",
            "probe P2", "defect"),
    Finding("PUS-10", "TC[20,3] on a measured parameter",
            "accepted (TM[1,7]); the model overwrites the value on its next tick",
            "ST[20] sets on-board parameters (ECSS-E-ST-70-41C 6.20); a sensor reading is not one",
            "the console shows success for a set that does nothing lasting", "probe P4", "defect"),
    Finding("PUS-11", "Time field", "CUC 4+2 octets with an implicit P-field (J2000 epoch)",
            "the time field format is a mission choice (7.4.3.1); CUC per CCSDS 301.0-B [to confirm]",
            "conformant", "static", "info"),
]


def findings(severity: str | None = None) -> list[Finding]:
    return [f for f in FINDINGS if severity is None or f.severity == severity]


def check_packet(raw: bytes, prof: P.Profile | str = P.EOSAT1) -> list[str]:
    """Problems of one packet under a profile ([] when it conforms)."""
    try:
        pk = P.parse(raw, prof)
    except ValueError as e:
        return [str(e)]
    probs = list(pk.problems)
    if pk.sec_hdr != 1:
        probs.append("secondary header flag 0: PUS packets carry a secondary header")
    if pk.seq_flags != 3:
        probs.append(f"sequence flags {pk.seq_flags}: EOSAT-1 sends unsegmented packets (3)")
    return probs


def overhead_octets(prof: P.Profile | str) -> dict[str, int]:
    """Fixed octets per packet (primary + secondary header + CRC) of a profile."""
    p = P.profile(prof)
    return {"tm": 6 + p.tm_sec_len + 2, "tc": 6 + p.tc_sec_len + 2}


# ---------------------------------------------------------------- spacepackets cross-check
def spacepackets_version() -> str | None:
    try:
        from importlib.metadata import version
        return version("spacepackets")
    except Exception:  # noqa: BLE001
        return None


def sp_tc(apid: int, service: int, subtype: int, data: bytes = b"", seq: int = 0) -> bytes:
    """A PUS-C TC built by spacepackets (independent route for the PUS-C profile)."""
    import inspect
    from spacepackets.ecss import PusTc
    key = "message_subtype" if "message_subtype" in inspect.signature(PusTc).parameters else "subservice"
    return PusTc(service=service, apid=apid, seq_count=seq, app_data=bytes(data), **{key: subtype}).pack()


def sp_parse_header(raw: bytes) -> dict:
    """Primary header, CRC check and PUS version of any packet as read by spacepackets."""
    from spacepackets.ccsds.spacepacket import SpacePacketHeader
    from spacepackets.ecss import check_pus_crc, peek_pus_packet_info
    h = SpacePacketHeader.unpack(raw[:6])
    n = h.packet_len
    out = {"apid": h.apid, "seq": h.seq_count, "type": int(h.packet_type), "data_len": h.data_len,
           "packet_len": n, "crc_ok": check_pus_crc(raw[:n])}
    try:
        out["pus_version"] = peek_pus_packet_info(raw[:n]).pus_version.name
    except Exception as e:  # noqa: BLE001 - an unknown version is itself a result
        out["pus_version"] = f"unreadable: {e}"
    return out


def sp_parse_tc(raw: bytes) -> dict:
    from spacepackets.ecss import PusTc
    tc = PusTc.unpack(raw)
    sub = tc.message_subtype if hasattr(type(tc), "message_subtype") else tc.subservice
    return {"apid": tc.apid, "seq": tc.seq_count, "service": tc.service, "subtype": sub,
            "app_data": bytes(tc.app_data), "source_id": tc.source_id}


def s1_request_id_pusc(apid: int, seq: int, ptype: int = 1, seq_flags: int = 3) -> int:
    """PUS-C request ID: version(3) type(1) flag(1) APID(11) seq flags(2) seq count(14)."""
    return struct.unpack(">I", struct.pack(">HH", (ptype << 12) | (1 << 11) | apid,
                                           (seq_flags << 14) | seq))[0]
