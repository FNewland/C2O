"""The external OBSW state machine without any I/O: PUS 1/3/5/17/20, HK, FDIR, routing."""
import struct

import pytest
import yaml

from fsw_sil_testutil import EXAMPLES
from c2o_fsw_sil import packets as P
from c2o_fsw_sil import services as S
from c2o_fsw_sil.obsw import Obsw, ObswConfig, SensorFrame

T0 = 849312000.0


@pytest.fixture
def obsw(db):
    cfg = ObswConfig.from_dict(yaml.safe_load((EXAMPLES / "obsw_eps.yaml").read_text()), db)
    return Obsw(cfg, db)


def _nominal(db) -> dict:
    vals = {pid: 0.0 for pid, _, _ in db.hk[1].params}
    vals.update({0x0100: 32.7, 0x0101: 90.0, 0x0102: 20.0, 0x0105: 32.69, 0x0107: 60.0, 0x0110: 1})
    return vals


def _tms(pkts):
    return [P.parse(p) for p in pkts]


def _kinds(pkts):
    return [(p.service, p.subtype) for p in _tms(pkts)]


def tc(service, subtype, data=b"", seq=1):
    return P.build_tc(1, service, subtype, data, seq=seq)


def test_connection_test_verification_order(obsw):
    out = obsw.handle_tc(tc(17, 1, seq=42), T0)
    assert _kinds(out) == [(1, 1), (1, 3), (17, 2), (1, 7)]
    pk = _tms(out)
    assert S.parse_s1(1, pk[0].data)["request_id"] == (1 << 14) | 42
    assert S.parse_s1(3, pk[1].data)["seq"] == 42 and pk[2].data == b""
    assert all(p.crc_ok and p.obt == T0 and p.first_octet == 0x10 for p in pk)
    assert [p.seq for p in pk] == [1, 2, 3, 4]                       # own source sequence count


def test_hk_one_shot_needs_sensors_then_reports_values(obsw, db):
    out = obsw.handle_tc(tc(3, 27, struct.pack(">H", 1)), T0)
    assert _kinds(out)[-2:] == [(1, 8), (5, 3)] and S.parse_s1(8, _tms(out)[-2].data)["code"] == S.ERR["state"]
    obsw.on_sensors(SensorFrame(T0 + 1, _nominal(db)))
    out = obsw.handle_tc(tc(3, 27, struct.pack(">H", 1), seq=2), T0 + 1)
    assert _kinds(out) == [(1, 1), (1, 3), (3, 25), (1, 7)]
    hk = _tms(out)[2]
    assert len(hk.raw) == 105
    vals = db.hk[1].unpack(hk.data)
    assert vals[0x0101] == pytest.approx(90.0) and vals[0x0105] == pytest.approx(32.69)


def test_hk_pack_matches_independent_struct_route(db):
    # Second route: pack SID 1 by hand from the YAML rows with struct, no HkStructure code.
    import yaml as y
    rows = [s for s in y.safe_load((db.root / "telemetry/hk_structures.yaml").read_text())["structures"]
            if s["sid"] == 1][0]["parameters"]
    vals = _nominal(db)
    by_hand = struct.pack(">H", 1) + b"".join(
        struct.pack(">" + r["pack_format"], int(round(vals.get(int(str(r["param_id"]), 0), 0.0) * r.get("scale", 1))))
        for r in rows)
    assert db.hk[1].pack(vals) == by_hand
    assert db.hk[1].unpack(by_hand)[0x0100] == pytest.approx(32.7)
    sat = db.hk[1].pack({0x0100: 1e9, 0x0102: -1e9})                # saturation, not wrap
    assert struct.unpack(">H", sat[2:4])[0] == 65535 and struct.unpack(">h", sat[6:8])[0] == -32768


def test_periodic_hk_on_obt_enable_disable_interval(obsw, db):
    obsw.on_sensors(SensorFrame(T0, _nominal(db)))
    n = sum(len(obsw.tick(T0 + 0.25 * k)) for k in range(0, 41))      # 10 s at 1 s interval
    assert n == 11                                                     # at 0, 1, ..., 10 s
    assert _kinds(obsw.handle_tc(tc(3, 6, struct.pack(">H", 1)), T0 + 10.1))[-1] == (1, 7)
    assert sum(len(obsw.tick(T0 + 10.1 + k)) for k in range(5)) == 0
    obsw.handle_tc(tc(3, 31, struct.pack(">Hf", 1, 2.0)), T0 + 15)
    obsw.handle_tc(tc(3, 5, struct.pack(">H", 1)), T0 + 15)
    n = sum(len(obsw.tick(T0 + 15 + 0.5 * k)) for k in range(0, 21))  # 10 s at 2 s
    assert n in (5, 6)
    bad = obsw.handle_tc(tc(3, 31, struct.pack(">Hf", 1, 5000.0)), T0 + 30)
    assert _kinds(bad)[-2:] == [(1, 8), (5, 3)] and obsw.hk_interval[1] == 2.0


def test_events_monitors_repetition_disable_and_action(obsw, db):
    v = _nominal(db)
    assert obsw.on_sensors(SensorFrame(T0, v)) == []
    v.update({0x0101: 15.0, 0x0105: 28.0})
    out = obsw.on_sensors(SensorFrame(T0 + 1, v))
    ev = [S.parse_event(p.data) for p in _tms(out)]
    assert [e["event_id"] for e in ev] == [0x0101]                     # BUS_UV needs 2 samples
    assert _tms(out)[0].subtype == 3                                   # MEDIUM -> TM[5,3]
    acts = obsw.take_actuator()
    assert [(a.service, a.subtype, a.data) for a in acts] == [(8, 1, b"\x14\x06")]   # EPS_POWER_OFF(6)
    out = obsw.on_sensors(SensorFrame(T0 + 2, v))
    assert [S.parse_event(p.data)["event_id"] for p in _tms(out)] == [0x0103]
    assert obsw.on_sensors(SensorFrame(T0 + 3, v)) == []               # edge, not level
    obsw.handle_tc(tc(5, 6, struct.pack(">H", 0x0102)), T0 + 4)
    v[0x0101] = 5.0
    assert obsw.on_sensors(SensorFrame(T0 + 5, v)) == []               # CRITICAL disabled
    assert obsw.counters["events_suppressed"] == 1
    v[0x0101] = 50.0
    obsw.on_sensors(SensorFrame(T0 + 6, v))
    obsw.handle_tc(tc(5, 5, struct.pack(">H", 0x0102)), T0 + 7)
    v[0x0101] = 5.0
    out = obsw.on_sensors(SensorFrame(T0 + 8, v))
    assert {S.parse_event(p.data)["event_id"] for p in _tms(out)} == {0x0101, 0x0102}


def test_parameters_report_set_and_refusals(obsw, db):
    obsw.on_sensors(SensorFrame(T0, _nominal(db)))
    out = obsw.handle_tc(tc(20, 1, struct.pack(">H", 0x0101)), T0)
    rep = S.parse_param_report(_tms(out)[2].data)
    assert _kinds(out) == [(1, 1), (1, 3), (20, 2), (1, 7)] and rep["value"] == pytest.approx(90.0)
    out = obsw.handle_tc(tc(20, 3, struct.pack(">Hf", 0x0139, 4.0)), T0)
    assert _kinds(out)[-1] == (1, 7) and obsw.value(0x0139) == 4.0
    assert [(a.service, a.subtype) for a in obsw.take_actuator()] == [(20, 3)]
    for data, code in ((struct.pack(">Hf", 0x0139, 99.0), S.ERR["bad_data"]),
                       (struct.pack(">Hf", 0x0101, 50.0), S.ERR["state"])):
        out = obsw.handle_tc(tc(20, 3, data), T0)
        assert _kinds(out)[-2] == (1, 8) and S.parse_s1(8, _tms(out)[-2].data)["code"] == code
        assert S.parse_event(_tms(out)[-1].data)["event_id"] == S.EV_COMMAND_REJECTED


def test_acceptance_failures(obsw):
    bad = bytearray(tc(17, 1))
    bad[-2:] = b"\x00\x00"
    out = obsw.handle_tc(bytes(bad), T0)
    assert _kinds(out) == [(1, 2), (5, 3)]
    assert S.parse_s1(2, _tms(out)[0].data)["reason"].startswith("TC packet error control")
    out = obsw.handle_tc(tc(17, 9), T0)
    assert _kinds(out)[0] == (1, 2) and S.parse_s1(2, _tms(out)[0].data)["code"] == S.ERR["unknown_subtype"]
    out = obsw.handle_tc(tc(20, 3, b"\x01\x39"), T0)
    assert S.parse_s1(2, _tms(out)[0].data)["code"] == S.ERR["bad_data"]


def test_routing_table(obsw):
    owns = lambda s, t, d=b"": obsw.owns(P.parse(tc(s, t, d)))  # noqa: E731
    assert owns(17, 1)
    assert owns(3, 27, struct.pack(">H", 1)) and not owns(3, 27, struct.pack(">H", 2))
    assert not owns(3, 1, struct.pack(">H", 1))                   # create SID: simulator
    assert owns(5, 6, struct.pack(">H", 0x0101)) and not owns(5, 6, struct.pack(">H", 0x0201))
    assert owns(20, 1, struct.pack(">H", 0x0105)) and not owns(20, 1, struct.pack(">H", 0x0201))
    assert owns(20, 3, struct.pack(">Hf", 0x0139, 1)) and not owns(8, 1, b"\x13\x06")


def test_config_errors(db):
    base = yaml.safe_load((EXAMPLES / "obsw_eps.yaml").read_text())
    for bad in ({"colour": 1}, {"hk": [{"sid": 99}]}, {"monitors": [{"param": "eps.nope", "low": 1}]},
                {"actions": [{"on_event": 0x0101, "tc": "NO_SUCH_TC"}]}, {"profile": "pus-z"}):
        with pytest.raises((ValueError, KeyError)):
            ObswConfig.from_dict(base | bad, db)
