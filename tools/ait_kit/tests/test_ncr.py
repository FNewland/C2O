"""NCR records against the ECSS-Q-ST-10-09C Annex A field list."""
from aitk_common import EXAMPLES
from c2o_ait_kit import drd, ncr
from c2o_ait_kit.cases import run_ncr_log


def test_template_has_every_drd_field():
    t = ncr.template("NCR-001", description="x")
    d = drd.load("ncr")
    assert len(d.headings) == 38 and set(d.keys()) <= set(t)
    assert t["status"] == "open" and t["description"] == "x"


def test_rules():
    rec = ncr.template("NCR-002", nc_item="OBC", procedure_no="P v1", nc_observation="d",
                       activity="a", description="d", initiator="i")
    assert ncr.check(rec) == []
    closed = dict(rec, status="closed", classification="major", disposition="glue")
    probs = ncr.check(closed)
    assert any("disposition" in p for p in probs) and any("close_out" in p for p in probs)
    assert any("customer_nrb_dispositions" in p for p in probs)
    assert any("rfw_id" in p for p in ncr.check(dict(rec, request_for_waiver="yes")))
    assert any("unknown field" in p for p in ncr.check(dict(rec, colour="red")))


def test_v1_ncr_017_example():
    """V1 Appendix C.4 NCR-017 lacks the DRD 'Verification' field (PA close-out of each NRB
    action), so the closed record is reported incomplete: the example exits 1 on purpose."""
    r = run_ncr_log(EXAMPLES / "ncr_log_tvac.yaml")
    assert not r.passed
    assert r.data["problems"]["NCR-017"] == ["closed NCR: verification is empty"]
    assert r.data["summary"] == {"ncrs": 1, "open": 0, "closed": 1, "major": 1, "minor": 0,
                                 "unclassified": 0, "incomplete": 1}
