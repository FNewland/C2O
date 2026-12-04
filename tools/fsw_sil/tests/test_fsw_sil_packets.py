"""Packets, CRC, CUC and framing: published vectors, both profiles, independent routes."""
import binascii
import struct

import pytest

from fsw_sil_testutil import BENCH
from c2o_fsw_sil import framing as F
from c2o_fsw_sil import packets as P
from c2o_fsw_sil import services as S

ECSS_VECTORS = [("0000", 0x1D0F), ("000000", 0xCC9C), ("abcdef01", 0x04A2), ("1456f89a0001", 0x7FD5)]


@pytest.mark.parametrize("data,crc", ECSS_VECTORS)
def test_crc_ecss_annex_a_vectors_two_routes(data, crc):
    raw = bytes.fromhex(data)
    assert P.crc16(raw) == crc                                   # route 1: table-driven
    assert binascii.crc_hqx(raw, 0xFFFF) == crc                  # route 2: stdlib bitwise CRC-CCITT


def test_crc_check_value_and_residue():
    assert P.crc16(b"123456789") == 0x29B1
    pkt = P.build_tc(1, 17, 1, seq=1)
    assert P.crc16(pkt) == 0                                     # residue 0 over data + CRC


def test_s7_tc17_1_octets():
    assert P.hexs(P.build_tc(1, 17, 1, seq=1)) == "18 01 C0 01 00 04 20 11 01 7A 41"   # S7 NUMBERS 5-1


def test_spacepackets_published_examples_reproduced():
    assert P.build_tc(1, 17, 1, seq=0, prof=P.PUSC).hex() == "1801c00000062f110100 00161d".replace(" ", "")
    assert P.build_tm(1, 17, 2, seq=0, prof=P.PUSC_NOTIME).hex() == "0801c000000820110200000000 86d7".replace(" ", "")


def test_spacepackets_cross_check():
    sp = pytest.importorskip("spacepackets")
    from c2o_fsw_sil import compat as C
    for seq, data in ((0, b""), (5, b"\x01\x01"), (0x3FFF, bytes(range(40)))):
        ours = P.build_tc(1, 20, 1, data, seq=seq, prof=P.PUSC)
        assert ours == C.sp_tc(1, 20, 1, data, seq)               # PUS-C TC octet for octet
        back = C.sp_parse_tc(P.build_tc(7, 3, 27, data, seq=seq, prof=P.PUSC))
        assert (back["apid"], back["seq"], back["service"], back["subtype"], back["app_data"]) == (7, seq, 3, 27, data)
    eo_tm = P.build_tm(1, 3, 25, b"\x00\x01" + bytes(86), seq=9, obt=12.5)
    h = C.sp_parse_header(eo_tm)
    assert h["crc_ok"] and h["packet_len"] == len(eo_tm) == 105 and h["pus_version"] == "PUS_A"   # finding PUS-01
    assert sp.__name__ == "spacepackets"


@pytest.mark.parametrize("prof", ["eosat1", "pus-c", "pus-c-notime"])
def test_build_parse_round_trip(prof):
    tc = P.build_tc(0x7FE, 20, 3, b"\x01\x39\x40\x80\x00\x00", seq=0x3FFF, prof=prof, source_id=0x1234)
    pk = P.parse(tc, prof)
    assert (pk.is_tc, pk.apid, pk.seq, pk.service, pk.subtype, pk.data, pk.crc_ok, pk.problems) == \
        (True, 0x7FE, 0x3FFF, 20, 3, b"\x01\x39\x40\x80\x00\x00", True, [])
    if P.profile(prof).tc_source_id:
        assert pk.source_id == 0x1234
    tm = P.build_tm(5, 5, 3, b"\x01\x01\x03", seq=77, obt=849312000.5, prof=prof, counter=3, dest_id=9)
    pk = P.parse(tm, prof)
    assert (pk.service, pk.subtype, pk.data, pk.crc_ok, pk.problems) == (5, 3, b"\x01\x01\x03", True, [])
    if P.profile(prof).time_octets:
        assert pk.obt == pytest.approx(849312000.5, abs=1 / 65536)
    # length field: octets after the primary header minus 1 (CCSDS 133.0-B-2)
    assert struct.unpack(">H", tm[4:6])[0] == len(tm) - 7


def test_overhead_closed_form():
    from c2o_fsw_sil.compat import overhead_octets
    for prof in ("eosat1", "pus-c"):
        o = overhead_octets(prof)
        assert o["tc"] == len(P.build_tc(1, 17, 1, prof=prof))
        assert o["tm"] == len(P.build_tm(1, 17, 2, prof=prof))
    assert overhead_octets("pus-c")["tm"] - overhead_octets("eosat1")["tm"] == 4
    assert overhead_octets("pus-c")["tc"] - overhead_octets("eosat1")["tc"] == 2


def test_cuc_round_trip_and_bounds():
    for s in (0.0, 1.5, 849312000.5, 2**32 - 1 + 65535 / 65536):
        assert P.cuc_unpack(P.cuc_pack(s)) == pytest.approx(s, abs=1 / 65536)
    assert P.cuc_pack(849312000.5).hex() == "329f79008000"          # S7 NUMBERS 5-27 time field
    with pytest.raises(ValueError):
        P.cuc_pack(-1)


def test_parse_problems():
    bad = bytearray(P.build_tc(1, 17, 1, seq=1))
    bad[-1] ^= 0xFF
    assert "CRC mismatch" in P.parse(bytes(bad)).problems
    eo = P.build_tm(2, 3, 25, bytes(12), seq=1)
    assert any("PUS version 1" in p for p in P.parse(eo, "pus-c").problems)
    with pytest.raises(ValueError):
        P.parse(P.build_tm(1, 17, 2, seq=1), "pus-c")        # 9-octet header read as 13
    with pytest.raises(ValueError):
        P.parse(b"\x18\x01\xc0\x01\x00\x30\x20")
    with pytest.raises(ValueError):
        P.build_tc(0x800, 17, 1)


def test_framing_round_trip_with_vc_escape():
    a, b = P.build_tm(1, 3, 25, b"\x00\x01", seq=1), P.build_tm(1, 5, 1, b"\x00\x01\x01", seq=2)
    stream = F.frame(a) + F.frame(b, vcid=1) + F.frame(a)
    d = F.Deframer()
    out = []
    for i in range(0, len(stream), 7):          # arbitrary chunking
        out += d.feed(stream[i:i + 7])
    assert out == [(0, a), (1, b), (0, a)]
    assert stream[len(F.frame(a)):len(F.frame(a)) + 3] == b"\xff\xff\x01"
    with pytest.raises(ValueError):
        F.frame(b"", 0)
    d2 = F.Deframer()
    assert d2.feed(b"\x00\x00" + F.frame(a)) == [(0, a)] and d2.resyncs == 2


def test_service_codecs():
    d = S.s1_data(2, 1, 100, 3, "x" * 300)
    info = S.parse_s1(2, d)
    assert (info["seq"], info["code"], len(info["reason"])) == (100, 3, S.NOTICE_MAX)
    assert S.parse_s1(3, S.s1_data(3, 1, 0x3FFF))["seq"] == 0x3FFF
    assert S.parse_s1(1, S.s1_data(1, 1, 100))["request_id"] == (1 << 14) | 100
    ev = S.parse_event(S.event_data(0x0101, 3, 849312000.9, "SoC low é"))
    assert ev == {"event_id": 0x0101, "severity": 3, "coarse": 849312000, "text": "SoC low "}
    rep = S.parse_param_report(S.param_report(0x0101, 63.4))
    assert rep["param_id"] == 0x0101 and rep["validity"] == 1 and rep["value"] == pytest.approx(63.4, rel=1e-6)


def test_benchmark_files_pass():
    from c2o_core import bench
    res = bench.run(bench.load_dir(BENCH))
    assert len(res) >= 12 and all(r.passed for r in res), [r.case.id for r in res if not r.passed]
    assert {r.case.status for r in res} == {"V", "consistency"}
