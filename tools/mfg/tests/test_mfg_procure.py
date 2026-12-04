"""Procurement plan: order-by dates checked forwards, float two ways, late and long-lead items."""
from datetime import timedelta
import math

import pytest

from c2o_mfg.cases import run_procurement
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml

CASE = EXAMPLES / "eosat1_procurement.yaml"


def test_eosat1_plan_passes_and_is_consistent():
    res = run_procurement(CASE)
    assert res.passed
    d = res.data
    assert d["ait"]["start"] == "2025-12-12" and d["ait"]["duration_wd"] == 85
    from datetime import date
    for it in d["items"]:
        need, ob = date.fromisoformat(it["need_date"]), date.fromisoformat(it["order_by"])
        # forward route: order-by + P80 lead + transit reaches the need date (whole days)
        assert ob + timedelta(days=math.ceil(it["lead_conf_d"] + 5 - 1e-9)) == need
        assert it["lead_p50_d"] <= it["lead_mean_d"] + 1e-6 or it["lead_p50_d"] <= it["lead_conf_d"]
        assert it["lead_conf_d"] >= it["lead_p50_d"]
        if it["status"] == "not ordered":
            assert it["float_d"] == (ob - date(2025, 3, 17)).days
        else:
            exp = date.fromisoformat(it["expected"])
            assert it["float_d"] == pytest.approx((need - exp).days - 5)
    assert {"EO1-1810-001", "EO1-1710-001", "EO1-1420-001"} <= {it["pn"] for it in d["items"]}
    assert "EO1-1990" not in {it["pn"] for it in d["items"]}          # allowance: not procured
    assert "EO1-1330-001" not in {it["pn"] for it in d["items"]}      # software: no lead time


def test_late_item_fails(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_procurement.yaml", lambda doc: doc.update({"status_date": "2025-09-01"}))
    res = run_procurement(d / "eosat1_procurement.yaml")
    assert not res.passed
    assert "EO1-1190-MDM9" in res.data["late"]


def test_long_lead_flag(tmp_path):
    d = copy_examples(tmp_path)
    # an earlier acceptance review pulls the AIT forward: the imager-class items must be released before CDR
    edit_yaml(d / "eosat1_procurement.yaml", lambda doc: doc["milestones"].update({"AR": "2025-09-01"}))
    res = run_procurement(d / "eosat1_procurement.yaml")
    assert "EO1-1410-001" in res.data["long_lead"]


def test_promised_date_late(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_procurement.yaml",
              lambda doc: doc["orders"][1].update({"promised": "2025-12-20"}))
    res = run_procurement(d / "eosat1_procurement.yaml")
    assert not res.passed and res.data["late"] == ["EO1-1710-001"]
