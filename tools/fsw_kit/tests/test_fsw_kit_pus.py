"""PUS-C coverage and the shipped standard file."""
import collections
import hashlib
import re

import pytest
import yaml

from c2o_fsw_kit import pus

DATA = pus.DATA


def test_standard_file_and_manifest():
    std = pus.load_standard()
    assert len(std.messages) == 318
    assert sorted(std.names) == [1, 2, 3, 4, 5, 6, 8, 9, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23]
    assert [m.subtype for m in std.of("TM", 1)] == [1, 2, 3, 4, 5, 6, 7, 8, 10]
    assert std.messages[("TM", 3, 25)].subservice == "housekeeping reporting"
    assert std.messages[("TC", 6, 2)].subservice == "raw data memory management"
    assert std.messages[("TC", 12, 17)].subservice == "functional monitoring"
    assert ("TC", 9, 128) not in std.messages and ("TC", 8, 1) in std.messages
    man = yaml.safe_load((DATA / "MANIFEST.yaml").read_text())
    for t in man["tables"].values():
        assert hashlib.sha256((DATA / t["file"]).read_bytes()).hexdigest() == t["sha256"]


def test_standard_file_rejects_bad_input(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("schema: other/1\n")
    with pytest.raises(pus.PusError):
        pus.load_standard(p)
    p.write_text(
        "schema: c2o.fsw_kit.pus_standard/1\nid: x\ndocument: x\nurl: x\nstatus: C\ndate_checked: x\n"
        "mission_subtype_min: 128\nservices:\n  1:\n    name: a\n    subservices: [s]\n    messages:\n"
        "      - {kind: TM, subtype: 1, subservice: t, clause: c, spec_clause: c, title: x}\n")
    with pytest.raises(pus.PusError):
        pus.load_standard(p)


def test_coverage_book_numbers(cfg_root):
    c = pus.coverage(cfg_root)
    t = c.totals
    assert t["telecommands"] == 220 and t["tc_services"] == 14 and t["configured_services"] == 15
    assert t["configured_without_tc"] == [1] and t["tc_services_not_configured"] == []
    assert t["s8_functions"] == 120 and t["s2_on_off_devices"] == 48
    assert t["criticality"] == {"caution": 15, "critical": 5, "normal": 1, "unmarked": 199}
    assert c.row(9).tc_classes == {128: "mission", 129: "mission"}
    assert c.row(15).tc_classes[128] == "mission"
    assert c.row(18).capacities == {"max_procedures": 16, "max_steps_per_procedure": 32}
    assert [s["capacity_packets"] for s in c.row(15).capacities["stores"]] == [18000, 2000, 10000, 500]
    assert 25 in c.row(3).tm_subtypes and c.row(5).tm_subtypes == [1, 2, 3, 4]
    ids = sorted(f.id for f in c.findings)
    assert ids == ["no-tc", "nonstandard-subtype"]
    assert any("TM[8,2]" in f.text for f in c.findings)
    hk = next(s for s in c.subservices if s.service == 3 and s.subservice == "housekeeping reporting")
    assert hk.used_tc == [5, 6, 27, 31] and len(hk.std_tc) == 9


def test_counts_independent(cfg_root):
    """Second route: count tc_catalog.yaml directly."""
    tc = yaml.safe_load((cfg_root / "commands/tc_catalog.yaml").read_text())["commands"]
    per = collections.Counter(c["service"] for c in tc)
    assert dict(per) == pus.coverage(cfg_root).totals["tc_per_service"]
    assert dict(per) == {2: 49, 3: 4, 5: 2, 6: 8, 8: 120, 9: 2, 11: 6, 12: 7, 13: 4, 15: 5, 17: 1, 18: 5,
                         19: 5, 20: 2}                                   # S7 NUMBERS.md Ch. 1
    svc = yaml.safe_load((cfg_root / "mcs/pus_services.yaml").read_text())["services"]
    assert len(svc) == 15
    func = [c["func_id"] for c in tc if c["service"] == 8]
    assert len(func) == len(set(func)) == 120


def test_tm_declared(cfg_root):
    c = pus.coverage(cfg_root, tm_declared=[(1, 1), (1, 7), (17, 2), (1, 9)])
    assert c.row(1).tm_classes == {1: "standard", 7: "standard", 9: "nonstandard"}
    assert c.row(17).tm_subtypes == [2]


def test_standard_clauses_contiguous():
    """Integrity of the extraction: in every service the message clauses 8.s.2.1 ... 8.s.2.k have no gap,
    and each clause names its own service."""
    std = pus.load_standard()
    by = {}
    for m in std.messages.values():
        sec, svc, two, k = m.clause.split(".")
        assert (sec, two, int(svc)) == ("8", "2", m.service)
        by.setdefault(m.service, []).append(int(k))
    for s, ks in by.items():
        assert sorted(ks) == list(range(1, len(ks) + 1)), s
