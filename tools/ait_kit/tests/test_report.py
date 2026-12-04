"""As-run -> test report: re-evaluation, margins, near-limit rule, deviations, NCR stubs, VCD evidence."""
import copy

import pytest
import yaml

from aitk_common import EXAMPLES
from c2o_ait_kit import report
from c2o_ait_kit.cases import build_procedure, run_report


@pytest.fixture(scope="module")
def bench():
    proc, _, _ = build_procedure(EXAMPLES / "ait_eps_001b_bench.yaml")
    asrun = yaml.safe_load((EXAMPLES / "ait_eps_001b_asrun.yaml").read_text(encoding="utf-8"))
    return proc, asrun


def test_example_report(bench):
    r = run_report(EXAMPLES / "ait_eps_001b_report.yaml")
    s = r.data["summary"]
    assert r.passed and r.data["verdict"] == "pass" and r.data["synthetic"]
    assert (s["pass"], s["fail"], s["done"], s["not_run"]) == (17, 0, 4, 0)
    assert s["tlm_checks"] == s["tlm_checks_passed"] == 7
    assert [x["ref"] for x in r.data["near_limit"]] == ["7.4"]
    assert s["min_margin_pct"] == pytest.approx(100 * 0.2 / 5.6)
    assert [q["verdict"] for q in r.data["requirements"]] == ["verified", "verified"]
    assert "ILLUSTRATIVE" in r.markdown and any("vcd_evidence" in k for k in r.documents)
    assert all(row.kind == "estimated" for row in r.rows)        # synthetic data never 'calculated'


def test_margin_closed_form():
    """Second route: hand values of the margin definition."""
    lo = {"condition": ">=", "value": 28.4}
    hi = {"condition": "<=", "value": 34.0}
    assert report.margin_pct(lo, 28.6, 34.0) == pytest.approx(0.2 / 5.6 * 100)
    assert report.margin_pct(hi, 28.6, 28.4) == pytest.approx(5.4 / 5.6 * 100)
    assert report.margin_pct({"condition": ">", "value": 70}, 78) == pytest.approx(8 / 70 * 100)
    assert report.margin_pct({"condition": "<", "value": 0}, -1) is None
    assert report.margin_pct({"condition": "==", "value": 3}, 3) is None


def test_failure_disagreement_and_missing(bench):
    proc, asrun = bench
    a = copy.deepcopy(asrun)
    recs = {r["ref"]: r for r in a["records"]}
    recs["7.4"]["measured"] = 28.1                       # below 28.4 but recorded 'pass'
    recs["2.5"].update(status="fail", measured=65.0, anomaly="AR-001")
    a["records"] = [r for r in a["records"] if r["ref"] != "1.5"]
    rep = report.evaluate(proc, a)
    kinds = sorted(d["kind"] for d in rep.deviations)
    assert kinds == ["disagreement", "not_run"]
    assert rep.summary["fail"] == 2 and rep.summary["not_run"] == 1
    assert [n["procedure_no"] for n in rep.ncrs] == ["AIT-EPS-001B v1.0, step 2.5", "AIT-EPS-001B v1.0, step 7.4"]
    assert rep.ncrs[0]["failure_report"] == "AR-001" and "65.0" in rep.ncrs[0]["description"]
    verdicts = {q["requirement"]: q["verdict"] for q in rep.requirements}
    assert verdicts == {"R-EPS-BUS": "failed", "R-EPS-BAT": "failed"}


def test_version_mismatch_and_schema_errors(bench):
    proc, asrun = bench
    a = copy.deepcopy(asrun)
    a["procedure"]["version"] = "1.1"
    rep = report.evaluate(proc, a)
    assert any(d["kind"] == "version" for d in rep.deviations)
    for bad in ({"schema": "x"}, dict(asrun, colour="blue"),
                dict(asrun, records=[{"ref": "1.1", "status": "ok"}]),
                dict(asrun, records=[{"ref": "1.1", "status": "pass"}, {"ref": "1.1", "status": "pass"}])):
        with pytest.raises(report.AsRunError):
            report.check_asrun(bad)


def test_unassessed_near_limit_fails(tmp_path):
    case = yaml.safe_load((EXAMPLES / "ait_eps_001b_report.yaml").read_text(encoding="utf-8"))
    case.pop("assessments")
    case.pop("expected")
    case["procedure"] = str(EXAMPLES / case["procedure"])
    case["asrun"] = str(EXAMPLES / case["asrun"])
    p = tmp_path / "r.yaml"
    p.write_text(yaml.safe_dump(case), encoding="utf-8")
    r = run_report(p)
    assert not r.passed and r.data["verdict"] == "open"
    assert "[ASSESSMENT NEEDED]" in r.markdown
