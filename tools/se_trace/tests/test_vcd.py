"""VCD roll-up (D2 case B-6), ECSS DRD content, evidence, test matrix, SpaceCDF consistency."""
import json
import re

import pytest

from se_trace_testutil import EXAMPLES
from c2o_se_trace import cases, exchange, model, vcd

VCD_FILE = EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml"


def test_b6_rollup_at_ar():
    lines, hdr = model.load_vcd(VCD_FILE)
    r = vcd.rollup(lines, hdr["stages"], "AR")
    assert r["n"] == 30 and r["due_by_at"] == 20 and r["closed_by_at"] == 14
    assert r["closed_by_at_pct"] == pytest.approx(70.0)
    assert r["closed_rfd"] == ["SR-MASS-001"] and r["closed_ops"] == ["SR-PWR-002"]
    assert len(r["open_ncr"]) == 6 and r["open_due"] == r["open_ncr"]
    assert r["open_iov"] == ["MR-001", "SR-AOCS-001", "SR-PL-001"]
    assert r["planned_per_stage"] == {"SRR": 0, "PDR": 0, "CDR": 8, "QR": 2, "AR": 10, "ORR": 7, "CRR": 3}
    assert r["achieved_cum"] == {"SRR": 0, "PDR": 0, "CDR": 6, "QR": 8, "AR": 14}
    assert r["methods_lines"] == {"A": 16, "T": 17, "I": 4, "R": 3, "D": 7} and r["multi_method_lines"] == 17
    assert r["by_level_code"] == {"MR": 3, "SR": 17, "SSR": 3, "IR": 4, "OR": 3}
    # second route: count by hand from the status list
    closed = [ln for ln in lines if ln.status.startswith("closed") and ln.closes_at in ("CDR", "QR", "AR")]
    assert len(closed) == 14


def test_drd_fields_of_ecss_e_st_10_02c_annex_b():
    """B.2.1 <6>: identifier, text, traceability, levels and stages, methods, link to the plan,
    compliance documents, compliance (yes/no/partial), close-out (open/closed), reasons."""
    keys = [k for k, _ in vcd.DRD_FIELDS]
    assert keys == ["id", "text", "traceability", "level_stage", "methods", "plan_link", "documents",
                    "compliance", "closeout", "reason"]
    lines, _ = model.load_vcd(VCD_FILE)
    rows, findings = vcd.drd_rows(lines, [], "VP-EOSAT1 §4")
    assert not findings and all(set(keys) <= set(r) for r in rows)
    by = {r["id"]: r for r in rows}
    assert by["SR-MASS-001"]["compliance"] == "no" and by["SR-MASS-001"]["closeout"] == "closed"
    assert by["SR-PWR-002"]["compliance"] == "partial" and by["MR-002"]["compliance"] == "yes"
    assert by["SR-THM-001"]["closeout"] == "open"


def test_evidence_auto_reads_the_power_budget_run():
    ev = model.load_evidence(EXAMPLES / "evidence")
    pwr = next(e for e in ev if e.id == "EV-PWR-0007")
    if not (EXAMPLES / "evidence" / pwr.document).resolve().is_file():
        pytest.skip("books/D2 cached power_budget run not present")
    assert vcd.evidence_result(pwr) is True
    res = cases.run_vcd(VCD_FILE, EXAMPLES / "evidence")
    assert res.passed and res.data["rollup"]["closed_by_at_pct"] == pytest.approx(70.0)


def test_failing_evidence_against_a_closed_line_is_reported(tmp_path):
    doc = tmp_path / "run.json"
    doc.write_text(json.dumps({"passed": False}), encoding="utf-8")
    ev = tmp_path / "ev.yaml"
    ev.write_text("schema: c2o.se_trace.evidence/1\nevidence:\n"
                  f"  - {{id: E1, requirement: MR-002, kind: analysis, document: {doc.name}, result: auto}}\n"
                  "  - {id: E2, requirement: NOPE-1, kind: test, result: pass}\n", encoding="utf-8")
    res = cases.run_vcd(VCD_FILE, ev)
    assert not res.passed
    assert any("MR-002" in f for f in res.data["findings"]) and any("NOPE-1" in f for f in res.data["findings"])


def test_test_matrix():
    res = cases.run_testmatrix(VCD_FILE, EXAMPLES / "evidence")
    rows = res.data["rows"]
    assert rows["SR-LCH-001"] == {"PFM random vibration": "PFM"}
    assert rows["IR-EPS-001"] == {"FlatSat bus test": "FlatSat"} and rows["IR-PL-001"] == {"EM imager on FlatSat": "EM"}
    assert "SR-THM-001" in res.data["uncovered"]


def test_closure_consistent_with_spacecdf_vcd(repo):
    """SpaceCDF's VCD roll-up (routers/analyses_vv.py _rollup and build_vcd_did) states closure as
    (passed + waived) / items; the tool's mapping of the same lines gives the same number."""
    import sys
    for pkg in ("spacecdf-server", "spacecdf-common"):
        sys.path.append(str(repo / "design" / "packages" / pkg / "src"))
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True         # write nothing into design/
    try:
        from spacecdf_server.routers import analyses_vv as av
    except Exception as e:  # noqa: BLE001
        sys.dont_write_bytecode = old
        pytest.skip(f"SpaceCDF server not importable: {e}")
    sys.dont_write_bytecode = old
    lines, _ = model.load_vcd(VCD_FILE)
    items = vcd.to_spacecdf_items(lines)
    did = av.build_vcd_did("EOSAT-1", items)
    total_row = [s for s in did["sections"] if s["number"] == "2"][0]["content"].splitlines()[-1]
    pct = float(re.search(r"\| (\d+) % \|$", total_row).group(1))
    assert pct == round(vcd.spacecdf_closure_pct(lines))
    roll = av._rollup(items)
    assert sum(v["passed"] + v["waived"] for v in roll.values()) == 21          # 19 closed + RFD + OPS
    assert exchange.SPACECDF_RTM_COLUMNS == av.RTM_COLUMNS


def test_import_of_a_spacecdf_rtm_export(tmp_path):
    csv_text = ",".join(exchange.SPACECDF_RTM_COLUMNS) + "\n" + "\n".join([
        "SR-001,The bus shall supply 28 V.,system,T,system,QR,FlatSat,28 V +/- 1 V,passed,TR-12,EPS,F-2",
        "SR-001,The bus shall supply 28 V.,system,A,system,CDR,,,passed,analysis:42,EPS,F-2",
        "SR-002,The mass shall be no more than 12 kg.,system,I,system,AR,,,waived,RFW-3,,",
        "SR-003,The link margin shall be at least 3 dB.,system,A,system,PDR,,,planned,,,"]) + "\n"
    reqs, lines = exchange.import_spacecdf_rtm(csv_text)
    assert [r.id for r in reqs] == ["SR-001", "SR-002", "SR-003"]
    assert reqs[0].method == ["A", "T"] and reqs[1].status == "closed-rfw"
    r = vcd.rollup(lines, ["PDR", "CDR", "QR", "AR"], "AR")
    assert r["closed_by_at"] == 3 and r["due_by_at"] == 4 and r["closed_rfw"] == ["SR-002"]
    with pytest.raises(model.SchemaError):
        exchange.import_spacecdf_rtm("a,b\n1,2\n")
