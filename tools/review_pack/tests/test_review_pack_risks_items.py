"""Risk register, scoring schemes, open items, tallies and the RID closure model."""
import numpy as np
import pytest

from review_pack_testutil import EXAMPLES, TOOLS, book_json
from c2o_review_pack import items, risks

# ECSS-M-ST-80C (31 July 2008) Figure 5-5 as printed (rows E..A, severity 1..5)
ECSS_FIG_5_5 = {"E": ["low", "medium", "high", "very high", "very high"],
                "D": ["low", "low", "medium", "high", "very high"],
                "C": ["very low", "low", "low", "medium", "high"],
                "B": ["very low", "very low", "low", "low", "medium"],
                "A": ["very low", "very low", "very low", "very low", "low"]}


def test_ecss_scheme_is_the_published_matrix():
    sc = risks.load_scheme("ecss_m_st_80c_example")
    for lk, letter in enumerate("ABCDE", start=1):
        assert [sc.band(lk, c) for c in range(1, 6)] == ECSS_FIG_5_5[letter]
    assert [b for b in sc.band_names() if not sc.acceptable(b)] == ["very high", "high", "medium"]


def test_d1_bands_by_score_and_by_hand():
    """Second route: the band of every cell from the score thresholds written out by hand."""
    sc = risks.load_scheme("d1_5x5")
    for lk in range(1, 6):
        for c in range(1, 6):
            s = lk * c
            hand = "critical" if s >= 16 else "high" if s >= 10 else "medium" if s >= 5 else "low"
            assert sc.band(lk, c) == hand
    with pytest.raises(risks.RiskError):
        sc.band(6, 1)


def test_register_against_chapter_10():
    """10A: scores, D1 bands and ECSS cells at PDR, positions at CDR, sums 77 and 57."""
    book = book_json("ch10_results.json")
    reg = risks.load_register(EXAMPLES / "risks_x09.yaml")
    pdr = risks.assess(reg, "PDR")
    by = {r["id"]: r for r in pdr["rows"]}
    for b in book["10A_register"]:
        r = by[b["id"]]
        assert (r["likelihood"], r["consequence"], r["score"], r["band"]) == (b["L"], b["C"], b["score"], b["band"])
        assert r["compare_band"] == b["ecss"].lower()
    assert pdr["counts"] == {k: book["10A_counts"][k] for k in ("critical", "high", "medium", "low")}
    assert pdr["sum_of_scores"] == book["10A_sum"]["pdr"] == 77
    cdr = risks.assess(reg, "CDR")
    for k, v in book["10A_cdr"].items():
        r = next(x for x in cdr["rows"] if x["id"] == k)
        assert (r["likelihood"], r["consequence"], r["band"]) == (v["L"], v["C"], v["band"])
    assert cdr["sum_of_scores"] == book["10A_sum"]["cdr"] == 57
    assert pdr["blocking"] == [] and risks.assess(reg, "SRR")["n"] == 0   # nothing assessed before PDR


def test_blocking_risk_without_mitigation(tmp_path):
    p = tmp_path / "r.yaml"
    p.write_text("schema: c2o.review_pack.risks/1\nscheme: d1_5x5\nrisks:\n"
                 "  - {id: R-1, title: x, likelihood: 4, consequence: 5}\n"
                 "  - {id: R-2, title: y, likelihood: 4, consequence: 5, mitigation: z}\n", encoding="utf-8")
    a = risks.assess(risks.load_register(p))
    assert a["blocking"] == ["R-1"] and a["counts"]["critical"] == 2


def test_tallies_against_chapter_9():
    """E9-2 RID counts and E9-3 NCR counts reproduce ch09_reviews.py (9A, 9B)."""
    b = book_json("ch09_results.json")
    s = items.load_items(EXAMPLES / "pdr" / "items_pdr.yaml")
    rid = items.tally_summary(next(t for t in s.tallies if t.type == "RID"))
    for k in ("raised", "withdrawn", "rejected", "valid", "major", "minor", "with_action", "to_board"):
        assert rid[k] == b["rid"][k], k
    assert rid["closed_collocation"] == b["rid"]["closed_at_collocation"]
    s = items.load_items(EXAMPLES / "ar" / "items_ar.yaml")
    ncr = items.tally_summary(next(t for t in s.tallies if t.type == "NCR"), "AR")
    assert ncr["open_by_review"]["QR"]["open"] == b["9B"]["ncr_open_qr"] == 11
    assert ncr["open_by_review"]["AR"]["open"] == b["9B"]["ncr_open_ar"] == 6
    assert ncr["open_by_review"]["QR"]["open_major"] == 3 and ncr["open_major_at_review"] == 2


def test_rid_closure_model_against_chapter_9_and_monte_carlo():
    b = book_json("ch09_results.json")["rid"]
    n_major = b["major"]
    groups = [(b["with_action"] - n_major, b["tau_minor"]), (n_major, b["tau_major"])]
    t = b["pdr_cdr_wk"]
    assert items.expected_open(t, groups) == pytest.approx(b["open_at_cdr"], rel=1e-12)
    assert items.p_any_open(t, n_major, b["tau_major"]) == pytest.approx(b["p_major_open_cdr"], rel=1e-12)
    t90 = items.time_to_close(0.9, groups)
    assert t90 == pytest.approx(b["t90_wk"], abs=0.01) and t90 <= b["t90_wk"]     # book steps on a 0.01-week grid
    # independent route: Monte Carlo of exponential closure times (seeded)
    rng = np.random.default_rng(20261204)
    n = 200_000
    mc = sum((rng.exponential(tau, (n, k)) > t).sum(1) for k, tau in groups)
    assert mc.mean() == pytest.approx(items.expected_open(t, groups), abs=0.01)


def test_item_records_open_at_a_review(tmp_path):
    p = tmp_path / "i.yaml"
    p.write_text("schema: c2o.review_pack.items/1\nitems:\n"
                 "  - {id: RID-1, type: RID, review: PDR, severity: major, status: accepted-action, closed_at: CDR}\n"
                 "  - {id: RID-2, type: RID, review: CDR, status: open}\n"
                 "  - {id: A-1, type: action, review: PDR, status: closed}\n", encoding="utf-8")
    s = items.load_items(p)
    at_pdr = items.summary(s, "PDR")["by_type"]
    assert at_pdr["RID"] == {"listed": 1, "open": 1, "open_major": 1, "open_ids": ["RID-1"]}
    assert items.summary(s, "CDR")["by_type"]["RID"]["open_ids"] == ["RID-2"]
    p.write_text("schema: c2o.review_pack.items/1\nitems:\n  - {id: X, type: RID, status: lost}\n", encoding="utf-8")
    with pytest.raises(items.ItemError, match="status"):
        items.load_items(p)


def test_ait_kit_ncr_log_is_read_as_data():
    log = TOOLS / "ait_kit" / "examples" / "eosat1" / "ncr_log_tvac.yaml"
    if not log.is_file():
        pytest.skip("ait_kit example not present")
    s = items.load_items(log)
    ncr = next(i for i in s.items if i.id == "NCR-017")
    assert ncr.type == "NCR" and ncr.severity == "major" and ncr.status == "closed"
