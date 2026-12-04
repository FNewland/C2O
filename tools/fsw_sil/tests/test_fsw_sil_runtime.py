"""The OBSW as a separate process on its own TM/TC ports (standalone mode, no simulator)."""
import json
import struct
import time

import pytest

from fsw_sil_testutil import EXAMPLES
from c2o_fsw_sil import harness as H
from c2o_fsw_sil import services as S

T0 = 849312000.0


@pytest.fixture
def standalone(db, tmp_path):
    vals = {str(pid): 0.0 for pid, _, _ in db.hk[1].params}
    vals.update({"256": 32.7, "257": 90.0, "261": 32.69})
    lines = []
    for k in range(40):
        v = dict(vals)
        if k >= 20:
            v["257"] = 15.0                                   # SoC drops: FDIR event
        lines.append(json.dumps({"obt": T0 + k, "params": v, "wait_s": 0.1}))
    replay = tmp_path / "frames.jsonl"
    replay.write_text("\n".join(lines))
    proc = H.ObswProcess(EXAMPLES / "obsw_eps.yaml", "standalone", eosat1_root=db.root, replay=replay,
                         speed=10.0).start()
    g = H.Ground("127.0.0.1", proc.ports["tc"], proc.ports["tm"], db=db)
    yield proc, g
    g.close()
    proc.stop()
    H.cleanup(proc.workdir)


def test_standalone_process_round_trip(standalone):
    proc, g = standalone
    g.wait(lambda rx: any(r.pk.service == 3 for r in rx), 10)
    seq, t0 = g.send(17, 1)
    assert [x[0] for x in g.wait_s1(seq, t0, 10)] == [1, 3, 7]
    assert (17, 2) in g.reports(t0)
    seq, t0 = g.send(20, 1, struct.pack(">H", 0x0101))
    assert [x[0] for x in g.wait_s1(seq, t0, 10)] == [1, 3, 7]
    assert any(v == pytest.approx(90.0) or v == pytest.approx(15.0) for _, v in g.samples(0x0101, t0))
    # a telecommand outside P1 scope is refused at acceptance when there is no simulator behind
    seq, t0 = g.send(8, 1, b"\x13\x06")
    assert [x[0] for x in g.wait_s1(seq, t0, 10)] == [2]
    # periodic HK at 1 s of OBT, and the FDIR event once SoC is 15 %
    g.wait(lambda rx: any(r.pk.service == 5 and S.parse_event(r.pk.data).get("event_id") == 0x0101 for r in rx), 15)
    hk = [r for r in g.rx if r.pk.service == 3 and r.pk.subtype == 25]
    assert len(hk) >= 10 and all(len(r.pk.raw) == 105 and r.pk.crc_ok for r in hk)
    obts = [r.pk.obt for r in hk]
    assert all(b > a for a, b in zip(obts, obts[1:]))
    proc.stop()
    log = proc.log()
    stop = [x for x in log if x["kind"] == "stop"][0]
    assert stop["status"]["counters"]["tc_received"] == 3
    assert any(x["kind"] == "actuate_dropped" for x in log)     # no simulator to actuate
    assert {x["kind"] for x in log} >= {"start", "up", "down", "stop"}
    time.sleep(0.1)
