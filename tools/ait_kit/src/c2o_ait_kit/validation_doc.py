"""VALIDATION.md for this package, written by ``c2o-ait_kit validate --document``.

Section 1 is the live benchmark table; sections 2 to 5 list the independent-route
checks in the tests, the EOSAT-1 numbers reproduced and the findings.
"""
from __future__ import annotations

import platform
from datetime import date

from . import __version__
from ._core import bench

ROUTES = [
    ("Steps, TC, Verify and GO/NO-GO counts of every shipped card (73 files)",
     "independent line scan with plain string tests (no regular expressions)", "equal",
     "test_card.py::test_every_card_matches_an_independent_line_scan"),
    ("COM-001 convertible Verify lines and tlm_check count (C7.3, C7.4)",
     "the constrained-form rules of V1 ch07_egse.py re-typed in the test", "equal (7, 11)",
     "test_procedure.py::test_book_regexes_as_second_route"),
    ("COM-001 commands and GO/NO-GO (C7.1)",
     "the MCS's own Markdown adapter (sim smo_common, GPL) run as a separate process", "equal (10, 7)",
     "test_procedure.py::test_sim_adapter_agrees_on_com001"),
    ("Canonical step lists generated from all cards",
     "the simulator's validate_steps run as a separate process, and this tool's clean-room checker",
     "0 problems in both", "test_procedure.py::test_all_cards_convert_to_valid_canonical_steps"),
    ("LEOP per-card steps, TC, Verify and classes (C13.24, C13.25)",
     "V1 analysis/ch13_svt_coverage.py parse() imported read-only (stdlib only, no bytecode written)",
     "equal card by card", "test_coverage.py::test_matches_book_leop_script"),
    ("CPT totals (C8.11, C8.13)", "independent line scan of the 13 files", "equal (112 / 227 / 292)",
     "test_coverage.py::test_cpt_counts_by_line_scan"),
    ("Functional-test duration (C8.14, P8.6)", "closed form by hand", "exact",
     "test_coverage.py::test_duration_closed_form_and_p8_6"),
    ("Margin to a limit in the report", "hand values (28.6 V in [28.4, 34.0] V: 3.571 %)", "exact",
     "test_report.py::test_margin_closed_form"),
    ("Recorded status against criterion", "re-evaluation from the measured value; injected disagreement caught",
     "caught", "test_report.py::test_failure_disagreement_and_missing"),
    ("DRD heading coverage in French", "same check with the French titles", "14 of 14",
     "test_ait_kit_cases_cli.py::test_french"),
    ("SpaceCDF Phase A limiting case", "services/ait.py DEFAULT_TESTS (read with ast) -> procedure header",
     "identification, facility, requirement links equal", "test_procedure.py::test_phase_a_limiting_case"),
]

NUMBERS = [
    ("C7.1", "COM-001 commands / GO-NO-GO", "10 / 7", "10 / 7", "examples/eosat1/ait_eps_001_procedure.yaml"),
    ("C7.2", "Verify lines in COM-001", "14", "14", "same"),
    ("C7.3", "Verify lines convertible / operator", "7 / 7", "7 / 7 (strict grammar)", "same"),
    ("C7.4", "tlm_check steps", "11", "11", "same"),
    ("C7.5", "Verifications G / S / O", "6 / 8 / 0", "6 / 8 / 0", "same"),
    ("C8.11", "Commissioning steps COM-001 to COM-013", "112", "112", "examples/eosat1/cpt_commissioning_coverage.yaml"),
    ("C8.12", "Steps G / S / O", "76 / 28 / 8", "76 / 28 / 8", "same"),
    ("C8.13", "TC / Verify lines in G + S steps", "215 / 275", "215 / 275", "same"),
    ("C8.14", "CPT duration (engineering estimate)", "6.9 h", "6.875 h", "same"),
    ("C8.14b", "Increase if a verification takes 1 min", "2.3 h", "2.29 h", "same"),
    ("P8.6", "LPT, 20 TC, 30 verifications, 30 min set-up", "1.08 h", "1.083 h", "c2o-ait_kit duration"),
    ("C13.24", "LEOP steps, TCs, verifications", "50, 63, 119", "50, 63, 119", "examples/eosat1/leop_svt_coverage.yaml"),
    ("C13.25", "Steps G / S / O", "30 / 17 / 3", "30 / 17 / 3", "same"),
    ("C13.26", "Steps O without a GPS signal simulator", "9 (18 %)", "9 (18 %)", "same"),
    ("V1-DR-08", "COM-001 step 6 GET_PARAM 0x0108 labelled 'total load power'", "found by reading",
     "found automatically (GET_PARAM_COMMENT warning)", "same as C7.1"),
]

FINDINGS = [
    "No disagreement with V1's published numbers. V1's C7.3/C7.4 depend on the grammar: with the "
    "`lenient` grammar (parenthetical remark before `within`, `returns to [a, b]`) COM-001 gives 9 "
    "convertible lines and 14 checks. The strict grammar is the default because it is the constrained "
    "form V1-DR-09 option (a) recommends and the one V1 counted.",
    "V1 Appendix C.2 example row 3.2 gives the bus band as [28.4, 34.6] V, which mixes the yellow-low "
    "(28.4 V) and red-high (34.6 V) limits of mcs/limits.yaml 0x0105; the COM-001 card, and so "
    "AIT-EPS-001, use the yellow band [28.4, 34.0] V. The appendix example should read 34.0 V (the card "
    "is the source); reported, not edited.",
    "V1 Appendix C.4 lists 14 NCR rows; the ECSS-Q-ST-10-09C Annex A DRD has 38 mandatory fields. The "
    "closed example NCR-017 has no 'Verification' entry (PA close-out of each NRB action), so "
    "`examples/eosat1/ncr_log_tvac.yaml` exits 1 on purpose.",
    "V1's two counting scripts differ in method (ch08 counts TC/Verify inside the steps, ch13 counts "
    "them anywhere in the file); on the shipped cards no annotation sits outside the steps, so both "
    "give the same totals as the tool.",
    "The ecss.nl page for ECSS-E-ST-10-03C Rev.1 labels the Annex C .docx 'Test-report-TPRO'; the "
    "standard's text calls Annex C the test procedure DRD. The tool follows the standard's text.",
]


def document() -> str:
    from .cli import BENCH_DIR
    res = bench.run(bench.load_dir(BENCH_DIR))
    n_pass = sum(r.passed for r in res)
    L = ["# c2o_ait_kit validation cases", "",
         f"Generated by `c2o-ait_kit validate --document` (version {__version__}) on {date.today().isoformat()} "
         f"with Python {platform.python_version()}. Benchmarks: {n_pass} of {len(res)} pass. Run "
         "`pytest tools/ait_kit/tests` for the checks of section 2.", "",
         "Status column: **V** = source read and confirmed on the date given (open ECSS PDFs, read with "
         "WebFetch); **consistency** = agreement with a number a C2O volume publishes in its "
         "`NUMBERS.md`, or with a C2O document; **engineering estimate** = no published benchmark exists "
         "for the method (the unit-time duration model), so its outputs are labelled that way and may not "
         "close a verification item.", "",
         "This tool generates documents. Its benchmarks are the ECSS DRDs (every heading present) and the "
         "counts V1 publishes; there is no published numerical case for converting an operations card.", "",
         "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(res, "md").rstrip(), "",
         "## 2. Independent-route checks (tests)", "",
         "| # | Quantity | Second route | Result | Test |", "|---|---|---|---|---|"]
    for i, (q, route, r, t) in enumerate(ROUTES, 1):
        L.append(f"| {i} | {q} | {route} | {r} | `{t}` |")
    L += ["", "## 3. EOSAT-1 numbers the tool reproduces (books/V1-assembly-integration-test/NUMBERS.md)", "",
          "| V1 number | Quantity | V1 value | Tool | Case |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} | `{e}` |" for a, b, c, d, e in NUMBERS]
    L += ["", "The G/S/O classifications are the V1 author's engineering judgement, copied into the case "
          "files as data; the tool counts them and checks that every step is classified.", "",
          "## 4. Findings", ""]
    L += [f"{i}. {f}" for i, f in enumerate(FINDINGS, 1)]
    L += ["", "## 5. Sources not verifiable here", "",
          "- `sim/docs/PROCEDURE_SCHEMA.md` is a C2O document, not an external publication; it is used as "
          "the definition of the MCS canonical form, and the simulator's own validator is run against every "
          "generated procedure.",
          "- ECSS-E-HB-10-03A (testing guidelines), named in TOOL_MAP T16, was not read for this tool; the "
          "DRD content comes from the standards themselves.", ""]
    return "\n".join(L)
