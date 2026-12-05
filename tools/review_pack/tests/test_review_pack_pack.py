"""Whole packs: D2 cases D-6 (PDR), D-7 (AR VCD page) and D-8 (byte-identical rebuild)."""
import json
import re

import pytest

from review_pack_testutil import EXAMPLES, PKG, SE_EXAMPLES, book_json, run_baseline
from c2o_review_pack import build, render, write_pack
from c2o_review_pack.pack import PackError


D2_PROP_PENDING = pytest.mark.xfail(
    strict=False,
    reason="books/D2 analysis/00_baseline_check.py reads prop.yaml isp_bol_s, removed with the iodine "
           "baseline of 2026-12-04 (docs/compliance/EOSAT1_IODINE_BASELINE.md). Remove when D2 is revised.")


@pytest.fixture(scope="module")
def pdr():
    return build(EXAMPLES / "pdr" / "pack_pdr.yaml")


@pytest.fixture(scope="module")
def ar():
    return build(EXAMPLES / "ar" / "pack_ar.yaml")


def _m(pk, budget, policy):
    return next(r for r in pk.sections["margins"] if r["budget"] == budget and r["policy"] == policy)


@D2_PROP_PENDING
def test_d6_pdr_margins_against_the_book(pdr, tmp_path):
    """Margins at PDR equal ch09_reviews.py 9A and the baseline script H1-H3 (run as a process)."""
    b = book_json("ch09_results.json")["9A_margins"]
    h = run_baseline(tmp_path)
    mass = _m(pdr, "mass", "d1_table_8_4")
    assert mass["margin_pct"] == pytest.approx(b["mass"]["margin_pct"], rel=1e-9)
    assert mass["allocation_for_zero_margin"] == pytest.approx(b["mass"]["need"], rel=1e-9)
    assert mass["total"] == pytest.approx(next(p for p in h["H1"]["phases"] if p["phase"] == "B")["wet"], rel=1e-9)
    assert _m(pdr, "power", "gsfc_std_1000_rev_i")["margin_vs_capability_pct"] == pytest.approx(b["power_pct"], rel=1e-9)
    assert _m(pdr, "power", "gsfc_std_1000_rev_i")["threshold_pct"] == b["gsfc_B"]
    assert _m(pdr, "dv", "eosat1_prop_rule")["margin"] == pytest.approx(b["dv_margin_eosat"], rel=1e-6)
    assert _m(pdr, "dv", "esa_sre_pa_2011_097")["margin"] == pytest.approx(b["dv_margin_esa"], rel=1e-6)
    assert _m(pdr, "dv", "eosat1_prop_rule")["required"] == pytest.approx(h["H3"]["req_eosat"], rel=1e-9)
    assert (round(mass["margin_pct"], 1), round(mass["allocation_for_zero_margin"], 2)) == (-24.6, 14.95)


def test_d6_pdr_outcome_requirements_and_risks(pdr):
    b = book_json("ch09_results.json")
    r = pdr.sections["requirements"]
    assert r["sr_allocated_pct"] == pytest.approx(b["9A_req"]["sr_alloc_pct"])
    assert r["method_pct"] == pytest.approx(b["9A_req"]["method_pct"])
    assert r["tbx_pct"] == pytest.approx(b["9A_req"]["tbx_pct"])
    g = pdr.sections["gates"]
    assert g["outcome"] == b["9A_score"]["outcome"] == "GO WITH ACTIONS"
    assert (g["must_fail"], g["must_partial"]) == (b["9A_score"]["must_fail"], b["9A_score"]["must_partial"])
    rk = pdr.sections["risks"]["counts"]
    assert (rk["critical"], rk["high"]) == (b["9A_risks"]["n_critical"], b["9A_risks"]["n_high"]) == (1, 3)
    c = pdr.sections["rid_closure"]
    assert c["expected_open"] == pytest.approx(b["rid"]["open_at_cdr"], rel=1e-12)
    assert not pdr.passed                                   # the mass margin is negative: exit status 1
    assert any("[ASSUMPTION D2 E9-1]" in a for a in pdr.assumptions)


def test_d7_vcd_page_at_ar(ar):
    """20 due, 14 closed, 6 open, 3 in orbit: equal to ch13_verification.py (13A) and to se_trace's roll-up."""
    from c2o_se_trace import model, vcd
    v = ar.sections["vcd"]
    assert (v["due"], v["closed"], len(v["open_due"]), len(v["open_iov"])) == (20, 14, 6, 3)
    b = book_json("ch13_results.json")["vcd"]
    assert v["planned_cum"]["AR"] == b["planned_cum"]["AR"] and v["achieved_cum"]["AR"] == b["achieved_cum_to_AR"]["AR"]
    assert v["open_due"] == b["open_ncr_ids"] and v["open_iov"] == b["open_iov_ids"]
    lines, _ = model.load_vcd(SE_EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml")
    assert vcd.rollup(lines, at="AR")["closed_by_at"] == v["closed"]
    ncr = next(t for t in ar.sections["items"]["tallies"] if t["type"] == "NCR")
    assert ncr["open_at_review"] == 6 and ncr["open_major_at_review"] == 2
    # D2 9B sanity check: six requirements open against NCRs match six NCRs open in the log
    assert len(v["open_ncr"]) == ncr["open_at_review"]


def test_d7_ar_outcome(ar):
    g = {r["id"]: r for r in ar.sections["gates"]["rows"]}
    assert g["AR-03"]["status"] == "F" and g["AR-04"]["status"] == "PA" and g["AR-01"]["status"] == "P"
    assert ar.sections["gates"]["outcome"] == "NO GO"      # two major NCRs open, no approved waiver (D2 9B)
    res = ar.sections["results"][0]
    assert res["requirements"] == ["SR-PWR-001", "SR-PWR-002"]


def test_d8_byte_identical_rebuild(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    write_pack(build(EXAMPLES / "pdr" / "pack_pdr.yaml"), a)
    write_pack(build(EXAMPLES / "pdr" / "pack_pdr.yaml"), b)
    names = sorted(p.name for p in a.iterdir())
    assert names == ["NUMBERS.md", "SHA256SUMS", "pack.html", "pack.json", "pack.md", "rid_sheet.csv"]
    for n in names:
        assert (a / n).read_bytes() == (b / n).read_bytes(), n
    write_pack(build(EXAMPLES / "pdr" / "pack_pdr.yaml"), a)            # rebuilt in place
    assert (a / "SHA256SUMS").read_bytes() == (b / "SHA256SUMS").read_bytes()
    text = (a / "pack.md").read_text(encoding="utf-8")
    assert str(PKG) not in text and "2024-07-15" in text            # no absolute path, no clock date
    assert "| 2024-07-15 |" in (a / "NUMBERS.md").read_text(encoding="utf-8")


def test_changed_input_changes_the_pack_hash(tmp_path):
    import shutil
    src = EXAMPLES / "pdr"
    dst = tmp_path / "examples" / "eosat1" / "pdr"
    shutil.copytree(EXAMPLES, tmp_path / "examples" / "eosat1")
    text = (dst / "pack_pdr.yaml").read_text(encoding="utf-8").replace("../../../../se_trace", str(PKG.parent / "se_trace"))
    (dst / "pack_pdr.yaml").write_text(text, encoding="utf-8")
    h0 = build(dst / "pack_pdr.yaml").inputs_sha
    (dst / "items_pdr.yaml").write_text((src / "items_pdr.yaml").read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert build(dst / "pack_pdr.yaml").inputs_sha != h0


def test_rid_sheet_columns_and_french(pdr):
    csv_text = render.rid_sheet(pdr, pdr.item_set)
    head = csv_text.splitlines()[0]
    assert head.startswith("RID,Review,Originator,") and "Supplier response" in head
    assert len(csv_text.splitlines()) == 6                       # header and five blank rows
    fr = render.markdown(pdr, "fr")
    assert "Décision recommandée : GO AVEC ACTIONS" in fr and "Registre des risques" in fr
    html = render.to_html(render.markdown(pdr), "x")
    assert html.count("<table>") == html.count("</table>") >= 5 and "<h1>" in html


def test_pack_json_is_complete(pdr):
    d = json.loads(json.dumps(pdr.as_dict(), default=str))
    assert d["review"] == "PDR" and d["phase"] == "B" and d["passed"] is False
    assert {"gates", "margins", "risks", "items", "requirements"} <= set(d["result"])


def test_pack_errors(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("schema: c2o.review_pack.pack/1\nreview: PDR\ncolour: red\n", encoding="utf-8")
    with pytest.raises(PackError, match="unknown keys"):
        build(p)
    p.write_text("schema: c2o.review_pack.pack/1\nreview: PDR\nrisks: missing.yaml\n", encoding="utf-8")
    with pytest.raises(PackError, match="not found"):
        build(p)
    p.write_text(f"schema: c2o.review_pack.pack/1\nreview: CDR\ngates: {EXAMPLES / 'pdr' / 'gates_pdr_d1.yaml'}\n",
                 encoding="utf-8")
    with pytest.raises(PackError, match="criteria are for PDR"):
        build(p)


def test_pack_from_se_trace_requirements(tmp_path):
    """Requirement status computed from se_trace files instead of counts (the 47-requirement seed set)."""
    from c2o_se_trace import graph, model
    p = tmp_path / "p.yaml"
    p.write_text(f"schema: c2o.review_pack.pack/1\nproject: EOSAT-1\nreview: SRR\nrequirements: "
                 f"{SE_EXAMPLES / 'requirements'}\n", encoding="utf-8")
    r = build(p).sections["requirements"]
    s = graph.structure(model.load_requirements(SE_EXAMPLES / "requirements"))
    assert r["n"] == s.n and r["method_pct"] == pytest.approx(s.method_pct) and r["orphans"] == s.orphans


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_review_pack").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
        assert not re.search(r"^\s*(from|import)\s+(jinja2|spacecdf)", text, re.M), path
