"""Write VALIDATION.md (``c2o-review_pack validate --report md --write VALIDATION.md``)."""
from __future__ import annotations

import platform
from datetime import date
from pathlib import Path

from . import __version__
from ._core import bench

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"

METHODS = [
    ("EVM indicators (CV, SV, CPI, SPI, EAC, VAC, TCPI)", "pmi_scott_2012_, doe_acme_",
     "validated: PMI 2012 TCPI scenarios and the DOE/Booz Allen ACME tables"),
    ("Earned schedule (Lipke interpolation; continuous root)", "apm_2010_",
     "validated: APM 2010 Appendix B"),
    ("Risk index, ECSS-M-ST-80C example scheme", "ecss_m_st_80c_", "validated: Figure 5-5 cell by cell"),
    ("Risk bands, D1 5 x 5", "d1_band_", "validated against the band limits D2 Chapter 10 quotes from D1"),
    ("RID action closure model (exponential)", "d2_rid_, d2_p93_",
     "engineering estimate: no published case; consistency with D2 only, Monte Carlo in the tests"),
    ("Budget margins at a review", "d2_d6_", "computed by tool T1 (c2o_se_trace, see its VALIDATION.md); consistency with D2 9A"),
    ("VCD page at a review", "d2_d7_", "computed by tool T1 roll-up; consistency with D2 13A"),
    ("Gate outcome rule", "-", "no numerical benchmark: truth table against D2's rule (ch09_reviews.py) and the SpaceCDF limiting case"),
    ("Stale-result detection", "-", "no numerical benchmark: D2 case D-9 on a copy of the configuration; git blob SHA by hand"),
    ("Byte-identical rebuild", "-", "D2 case D-8 in the tests"),
]

ROUTES = [
    "EVM: every indicator equals D2's 00_baseline_check.py (H5), run as a separate process, to 1e-12; "
    "the identity AC + (BAC - EV)/CPI = BAC/CPI; TCPI_EAC equals the CPI when EAC = BAC/CPI; the on-cost, "
    "on-schedule limiting case gives CPI = SPI = TCPI = 1.",
    "Earned schedule: Lipke's table interpolation converges to the continuous root of the beta PV curve "
    "as the table is refined (error < 1e-5 at 3 100 points); EV equal to PV(t) gives ES = t; the "
    "continuous route equals ch11_cpm.py 11D (ES 13.62 months, SPI(t) 0.908, forecast 34.1 months).",
    "Risk: the D1 band of all 25 cells recomputed from the score limits by hand; the ECSS scheme compared "
    "with Figure 5-5 as printed; scores, bands and ECSS cells equal ch10_risk_reserve.py (10A) for X-09 "
    "at PDR and CDR.",
    "RID closure: closed form against a seeded Monte Carlo (200 000 runs, within 0.01 action) and "
    "against ch09_reviews.py; t90 by root finding against the book's 0.01-week grid search.",
    "Margins: the PDR pack margins equal ch09_reviews.py 9A and the wet mass of 00_baseline_check.py H1 "
    "(run as a separate process).",
    "VCD: the AR pack roll-up equals ch13_results.json (13A) and a direct call of se_trace's rollup.",
    "Gate outcome: all 81 combinations of four must-pass statuses against the rule of ch09_reviews.py; "
    "SpaceCDF's gate_evaluator (imported, MIT) for the PDR gate: same criteria ids and must-pass count, "
    "not ready without evidence, ready when every must-pass criterion passes.",
    "Stale results: file hashes against git's blob SHA computed by hand; a key input changes only when its "
    "key changes (a comment in the file does not make the result stale).",
]

UNVERIFIED = [
    "ECSS-M-ST-10C Rev.1 §4.4.3 review objectives and NPR 7123.1D Appendix G: taken from D2 Appendix E "
    "Table E.2 (data/reviews.yaml), not re-read against the standards in this pass.",
    "ECSS-M-ST-10-01C Annex B RID fields: taken from D2 Chapter 9 Table 9.1 (data/rid_fields.yaml), not "
    "re-read against the standard in this pass.",
    "D1 §15.2 risk bands: taken from D2 Chapter 10 §10.1; D1 itself was not re-read.",
    "The DOE/Booz Allen EVM tutorial prints no date; its EAC slides use a rounded CPI (1.02) and are "
    "internally inconsistent (the fetched text gives two ETC totals), so only its status table is used.",
    "NASA/SP-2018-599 (NASA EVM Implementation Handbook) was read for the formulas (Appendix H glossary: "
    "CPI, SPI, CV, SV, TCPI_BAC, TCPI_EAC); it contains no numerical worked example in the text fetched.",
]


def _eosat1_rows() -> list[tuple[str, str, str, str]]:
    from .evm import evaluate, load_evm
    from .pack import build
    rows = []
    e = evaluate(load_evm(EXAMPLES / "evm_month15.yaml"))
    i, es = e["indicators"], e["earned_schedule"]
    rows += [("D-1 CV / SV (kCAD)", f"{i['cv']:.1f} / {i['sv']:.1f}", "-100.5 / -87.9", "App. D Table D.1; NUMBERS H5"),
             ("D-1 CPI / SPI", f"{i['cpi']:.3f} / {i['spi']:.3f}", "0.857 / 0.873", "NUMBERS 5.3"),
             ("D-2 EAC CPI / budget / composite (kCAD)", f"{i['eac_cpi']:.0f} / {i['eac_budget']:.0f} / {i['eac_composite']:.0f}",
              "1 465 / 1 356 / 1 576", "NUMBERS 5.4"),
             ("D-2 VAC (kCAD)", f"{i['vac']:.1f}", "-209.3", "App. D Table D.1"),
             ("D-3 TCPI", f"{i['tcpi_bac']:.3f}", "1.182", "NUMBERS 5.5"),
             ("D-4 forecast T/SPI (months)", f"{e['forecast_spi_months']:.1f}", "35.5", "NUMBERS 5.6"),
             ("11D earned schedule ES; SPI(t); forecast", f"{es['es']:.2f}; {es['spi_t']:.3f}; {es['ieac_t']:.1f}",
              "13.62; 0.908; 34.1", "NUMBERS_ch11 11.18")]
    pdr = build(EXAMPLES / "pdr" / "pack_pdr.yaml")
    m = {(r["budget"], r["policy"]): r for r in pdr.sections["margins"]}
    g, rk, c = pdr.sections["gates"], pdr.sections["risks"], pdr.sections["rid_closure"]
    rows += [("D-6 mass margin; allocation for zero margin", f"{m[('mass', 'd1_table_8_4')]['margin_pct']:.1f} %; "
              f"{m[('mass', 'd1_table_8_4')]['allocation_for_zero_margin']:.2f} kg", "-24.7 %; 14.96 kg", "ch09 9A"),
             ("D-6 power (C - D)/C", f"{m[('power', 'gsfc_std_1000_rev_i')]['margin_vs_capability_pct']:.1f} %", "41.2 %", "ch09 9A"),
             ("D-6 dV margin EOSAT-1 rule / ESA rule", f"{m[('dv', 'eosat1_prop_rule')]['margin']:+.1f} / "
              f"{m[('dv', 'esa_sre_pa_2011_097')]['margin']:+.1f} m/s", "+288.6 / +278.7 m/s", "ch09 9A"),
             ("D-6 critical / high risks", f"{rk['counts']['critical']} / {rk['counts']['high']}", "1 / 3", "ch09 9A"),
             ("D-6 outcome", g["outcome"], "GO WITH ACTIONS", "ch09 9A"),
             ("RID actions open at CDR; t90; P(major open)", f"{c['expected_open']:.2f}; {c['t90']:.1f} wk; "
              f"{c['p_major_open']:.3f}", "0.73; 18.3 wk; 0.496", "NUMBERS 9.10-9.12"),
             ("Sum of risk scores PDR", f"{rk['sum_of_scores']}", "77", "NUMBERS 10.3")]
    ar = build(EXAMPLES / "ar" / "pack_ar.yaml")
    v = ar.sections["vcd"]
    rows += [("D-7 VCD at AR: due, closed, open, in orbit", f"{v['due']}, {v['closed']}, {len(v['open_due'])}, "
              f"{len(v['open_iov'])}", "20, 14, 6, 3", "ch13 13A; ch09 9B")]
    return rows


def write_validation(path: Path, results: list) -> Path:
    ok = sum(r.passed for r in results)
    out = ["# c2o_review_pack validation cases", "",
           f"Generated by `c2o-review_pack validate --report md --write VALIDATION.md` (version {__version__}, "
           f"{date.today().isoformat()}, Python {platform.python_version()}). {ok} of {len(results)} "
           "benchmark cases pass; `pytest tools/review_pack/tests` runs them and the independent routes below.", "",
           "Status column: **V** = source read and confirmed (web fetch on 2026-12-04 unless stated); "
           "**consistency** = agreement with a number D2 already publishes (its scripts or NUMBERS.md).", "",
           "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md"),
           "## 2. Status of each method", "", "| Method | Benchmarks | Status |", "|---|---|---|"]
    for name, ids, st in METHODS:
        out.append(f"| {name} | {ids} | {st} |")
    out += ["", "## 3. Independent second routes (Principle 7)", ""] + [f"- {x}" for x in ROUTES]
    out += ["", "## 4. EOSAT-1 numbers reproduced from D2", "",
            "| Case | Tool | D2 | Where in D2 |", "|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in _eosat1_rows()]
    out += ["", "## 5. Sources not verified in this pass", ""] + [f"- {x}" for x in UNVERIFIED]
    out += ["", "## 6. Findings while reproducing D2", "",
            "- No number of Appendix D, Chapter 9, 10 or 11 disagrees with the tool beyond rounding.",
            "- NUMBERS.md row 5.5 prints TCPI 1.182 (correct to the unrounded EV and AC) but its hand check "
            "uses the rounded EV 603 and AC 703 and writes 653/553 = 1.181. The tool gives 1.1818; the row value "
            "stands, the hand check could quote 653.1/552.6.",
            "- ch09_reviews.py (9A) decides the outcome with a simplified rule (NO GO if more than one must-pass "
            "criterion fails, otherwise GO WITH ACTIONS if any fails or is partial). Chapter 9 §9.2.2 adds that a "
            "failed must-pass criterion needs a disposition in the change process. The tool implements the "
            "chapter's rule (switchable with `fail_needs_disposition: false`); for the EOSAT-1 PDR both give "
            "GO WITH ACTIONS because the mass criterion carries RFD-001.",
            "- The t90 of the RID model is 18.289 weeks by root finding; the script's 0.01-week grid search "
            "prints 18.29. Same number to the precision printed.",
            "- Appendix D.2 says SpaceCDF's gate criteria stop before QR; SpaceCDF's file now holds QR, AR and "
            "FRR review-record items too, and `gates-import` reads them.",
            "- The AR example evaluates the mass budget against 12.00 kg (tool T1's budget file). D2 9B records "
            "the mass RFD as closed at QR with a mission-specific allocation; T1's file does not carry that "
            "allocation, so the AR mass line fails. The pack lists it as a should criterion.", ""]
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    return path
