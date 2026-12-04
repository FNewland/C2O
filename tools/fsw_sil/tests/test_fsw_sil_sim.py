"""Against the real simulator, run as a separate GPL program (skipped when it cannot start here).

* the simulator's own packet builders (separate process) give the same octets as this codec;
* packets captured on the simulator's TM port conform to the EOSAT-1 profile and decode;
* SIL runs: COM-001 with the external OBSW (proxy mode), the WE15.3 comparison with the
  simulator's own model, the PUS probes, and replace mode on a patched copy of the simulator.
"""
import struct
import time

import pytest

from fsw_sil_testutil import EXAMPLES, patched_sim_tree, run_sim_builders
from c2o_fsw_sil import cases
from c2o_fsw_sil import compat as C
from c2o_fsw_sil import harness as H
from c2o_fsw_sil import packets as P
from c2o_fsw_sil import services as S

OBT = 849312000.5


def test_octets_equal_to_the_simulators_builders(sim, db):
    hk1 = {pid: 1.0 + 0.37 * k for k, (pid, _, _) in enumerate(db.hk[1].params)}
    job = {"tc": {"ping": {"apid": 1, "service": 17, "subtype": 1, "data_hex": "", "seq": 1},
                  "hk": {"apid": 1, "service": 3, "subtype": 27, "data_hex": "0001", "seq": 0x3FFF},
                  "set": {"apid": 1, "service": 20, "subtype": 3, "data_hex": struct.pack(">Hf", 0x139, 4.5).hex(),
                          "seq": 77}},
           "hk": {"sid1": {"apid": 1, "sid": 1, "seq": 9, "obt": OBT, "values": {str(k): v for k, v in hk1.items()},
                           "structure": [[p, f, s] for p, f, s in db.hk[1].params]}},
           "s1": {"acc": {"subtype": 1, "tc_apid": 1, "tc_seq": 100, "seq": 3, "obt": OBT},
                  "done": {"subtype": 7, "tc_apid": 1, "tc_seq": 100, "seq": 5, "obt": OBT}},
           "s1f": {"exe": {"subtype": 8, "tc_apid": 1, "tc_seq": 9, "seq": 6, "obt": OBT, "code": 3,
                           "reason": "HK interval 5000 s outside (0, 3600] s"}},
           "p20": {"soc": {"pid": 0x0101, "value": 63.4, "seq": 4, "obt": OBT}},
           "s17": {"pong": {"seq": 2, "obt": OBT}},
           "crc": {"v1": "0000", "v4": "1456f89a0001"}}
    ref = run_sim_builders(job)
    assert P.build_tc(1, 17, 1, seq=1).hex() == ref["ping"]
    assert P.build_tc(1, 3, 27, b"\x00\x01", seq=0x3FFF).hex() == ref["hk"]
    assert P.build_tc(1, 20, 3, struct.pack(">Hf", 0x139, 4.5), seq=77).hex() == ref["set"]
    assert P.build_tm(1, 3, 25, db.hk[1].pack(hk1), seq=9, obt=OBT).hex() == ref["sid1"]
    assert P.build_tm(1, 1, 1, S.s1_data(1, 1, 100), seq=3, obt=OBT).hex() == ref["acc"]
    assert P.build_tm(1, 1, 7, S.s1_data(7, 1, 100), seq=5, obt=OBT).hex() == ref["done"]
    assert P.build_tm(1, 1, 8, S.s1_data(8, 1, 9, 3, "HK interval 5000 s outside (0, 3600] s"),
                      seq=6, obt=OBT).hex() == ref["exe"]
    assert P.build_tm(1, 20, 2, S.param_report(0x0101, 63.4), seq=4, obt=OBT).hex() == ref["soc"]
    assert P.build_tm(1, 17, 2, b"", seq=2, obt=OBT).hex() == ref["pong"]
    assert (ref["v1"], ref["v4"]) == (0x1D0F, 0x7FD5)


def test_captured_simulator_tm_conforms_and_decodes(sim, db):
    s = H.SimProcess(root=sim, speed=4).start()
    try:
        for c in ({"type": "set_phase", "phase": 6}, {"type": "override_passes", "enabled": True}):
            s.instructor(c)
        g = H.Ground(s.host, 8001, 8002, db=db)
        try:
            time.sleep(1.0)
            seq, t0 = g.send(17, 1)          # an accepted TC also arms the auto-TX hold-down
            assert [x[0] for x in g.wait_s1(seq, t0, 15)] == [1, 3, 7]
            g.wait(lambda rx: sum(r.pk.service == 3 for r in rx) >= 4, 30)
            seq, t0 = g.send(20, 1, struct.pack(">H", 0x0101))
            g.wait_s1(seq, t0, 15)
            rx = list(g.rx)
        finally:
            g.close()
    finally:
        s.stop()
    assert rx and all(C.check_packet(r.pk.raw, "eosat1") == [] for r in rx)
    assert {r.pk.first_octet for r in rx} == {0x10}                            # finding PUS-01 on the wire
    hk = [r.pk for r in rx if r.pk.service == 3 and r.pk.subtype == 25 and r.pk.data[:2] == b"\x00\x01"]
    assert hk and all(len(p.raw) == 105 for p in hk)                          # S7 NUMBERS SID 1
    for p in hk:                                                               # decode/encode round trip
        assert db.hk[1].pack(db.hk[1].unpack(p.data)) == p.data
    p20 = [r.pk for r in rx if r.pk.service == 20 and r.pk.subtype == 2]
    assert p20 and len(p20[0].data) == 7                                       # finding PUS-06: validity octet
    obts = [p.obt for p in hk]
    assert all(b > a for a, b in zip(obts, obts[1:]))


def test_sil_proxy_com001_and_pus_services(sim):
    r = cases.run_case(EXAMPLES / "sil_com001_eps_checkout.yaml")
    assert r.passed, [(c.name, c.detail) for c in r.checks if not c.passed]
    run = r.data["run"]
    stats = run["obsw"]["stats"]
    assert stats["owned_tc"] >= 10 and stats["forwarded_tc"] >= 3
    assert stats["repack_differ"] == 0 and stats["repack_equal"] > 0          # sensor decode is lossless
    assert stats["shadow_hk"] > 0                                              # the simulator's SID 1 withheld
    assert any(a["label"].startswith("EPS_POWER_OFF") for a in run["obsw"]["actuations"])
    assert any(row.kind == "estimated" for row in r.rows)


def test_we15_3_comparison_identical(sim):
    r = cases.run_case(EXAMPLES / "sil_we15_3_compare.yaml")
    assert r.passed, [(c.name, c.detail) for c in r.checks if not c.passed]
    cmp_ = r.data["comparison"]
    assert cmp_["identical"] and cmp_["n"] == 8


def test_pus_probes_reproduce_findings(sim):
    r = cases.run_case(EXAMPLES / "sil_pus_probes.yaml")
    assert r.passed, [(c.name, c.detail) for c in r.checks if not c.passed]
    probes = {f.evidence for f in C.FINDINGS if f.evidence.startswith("probe")}
    assert probes == {"probe P1", "probe P2", "probe P3", "probe P4"}


def test_replace_mode_on_patched_simulator(sim, db, tmp_path):
    root = patched_sim_tree(tmp_path)
    if root is None:
        pytest.skip("the 'patch' program is not available to build a patched simulator copy")
    from c2o_fsw_sil import siltest
    case = siltest.load_case(EXAMPLES / "sil_com001_eps_checkout.yaml", db)
    out = siltest.run(case, db, mode="replace", sim_root=root)
    bad = [s["name"] for s in out["steps"] if not s["passed"]]
    assert not bad, bad
    st = out["obsw"]["status"]["counters"]
    assert st["sensor_frames"] > 5 and st["hk_reports"] > 5 and st["tc_received"] >= 12
    assert out["obsw"]["stats"]["sim_tm_in"] == 0                             # no TM tap: the bus carries it all
    time.sleep(0.1)
