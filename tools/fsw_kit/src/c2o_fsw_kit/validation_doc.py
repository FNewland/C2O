"""VALIDATION.md for this package, written by ``c2o-fsw_kit validate --document``.

Section 1 is the live benchmark table; sections 2 to 5 list the method status,
the independent-route checks in the tests, the EOSAT-1 numbers reproduced and
the findings.
"""
from __future__ import annotations

import platform
from datetime import date

from . import __version__
from ._core import bench

METHODS = [
    ("Liu-Layland utilisation bound", "sched.ll_bound, utilisation_tests", "benchmarked",
     "Wikipedia (n = 2), closed form (n = 3, n = 1000), Burns-Wellings sets A and B"),
    ("Hyperbolic bound", "sched.hyperbolic_product", "benchmarked", "Wikipedia example 2"),
    ("Response-time analysis (D <= T)", "sched.rta", "benchmarked",
     "Burns-Wellings sets C and D; S7 E-3 (consistency)"),
    ("Response-time analysis with given blocking B", "sched.rta", "benchmarked", "Chalmers PCP example R1, R2, R3"),
    ("Blocking term, priority ceiling (PCP/IPCP)", "sched.blocking_terms(protocol='pcp')", "benchmarked",
     "Chalmers PCP example B1, B2 (section lengths inferred from the printed values)"),
    ("Blocking term, priority inheritance (PIP)", "sched.blocking_terms(protocol='pip')", "engineering estimate",
     "no published numeric case; checked against the exact simulation (upper bound, tight at the worst phasing)"),
    ("Breakdown factor, largest WCET", "sched.breakdown_factor, max_wcet", "benchmarked",
     "S7 E-3 (consistency) and the closed form (1000 - 120)/2"),
    ("Fixed-priority simulation", "sched.simulate", "second route", "equals RTA on every benchmark set"),
    ("Priority inversion under none / PIP / IPCP", "inversion.simulate_jobs", "benchmarked",
     "S7 WE3.3 (consistency) with the closed forms 4 + 5 + 25 = 34 ms and 4 + 5 = 9 ms"),
    ("F Prime JSON dictionary reader", "dictionary.load_fprime", "benchmarked",
     "FPP JSON dictionary specification example (counts, opcode, id)"),
    ("XTCE reader and dictionary diff", "dictionary.load_xtce, diff", "benchmarked", "S7 WE6.3 (consistency)"),
    ("F Prime exporter", "dictionary.to_fprime", "second route", "round trip EOSAT-1 -> F Prime JSON -> diff is empty"),
    ("PUS-C coverage", "pus.coverage", "benchmarked",
     "S7 Appendix A Table A.1 and Ch. 1 counts (consistency); standard file against clause 8"),
]

ROUTES = [
    ("Response times of every benchmark task set and of E-3", "exact event-driven simulation over the hyperperiod "
     "(rational time)", "equal", "test_fsw_kit_sched.py::test_rta_equals_simulation"),
    ("RTA iteration sequence, Burns-Wellings set D task c and Chalmers R2, R3",
     "the iterations printed on the slides", "equal", "test_fsw_kit_sched.py::test_iteration_sequences"),
    ("Breakdown factor", "bisection on the exact RTA", "within 1e-6", "test_fsw_kit_sched.py::test_breakdown_two_routes"),
    ("Largest WCET", "linear search on the exact RTA (1 ms grid, as ch03_rta.py)", "equal",
     "test_fsw_kit_sched.py::test_max_wcet_two_routes"),
    ("Liu-Layland bound", "series limit ln 2 and 2(sqrt 2 - 1)", "within 1e-3 at n = 1000",
     "test_fsw_kit_sched.py::test_ll_bound_limits"),
    ("Harmonic set utilisation 1.0 is schedulable", "limiting case U = 1 (Liu and Layland)", "schedulable at k*",
     "test_fsw_kit_sched.py::test_breakdown_two_routes"),
    ("Inversion responses", "closed forms C_H + B_H and C_H + rest of section + C_M", "equal",
     "test_fsw_kit_inversion.py::test_closed_forms"),
    ("PIP blocking bound", "simulation at the worst phasing (H released 1 ns after L locks)", "equal to 1 ns (tight)",
     "test_fsw_kit_inversion.py::test_bound_is_tight_at_worst_phasing"),
    ("Dictionary diff", "round trip through the F Prime exporter", "no difference",
     "test_fsw_kit_dictionary.py::test_fprime_round_trip"),
    ("WE6.3 numbers", "independent count with xml.etree and yaml in the test", "equal",
     "test_fsw_kit_dictionary.py::test_xtce_independent_count"),
    ("PUS coverage counts", "independent count of tc_catalog.yaml in the test", "equal",
     "test_fsw_kit_pus.py::test_counts_independent"),
    ("Standard message list (318 types)", "clause numbers 8.s.2.1 ... 8.s.2.k contiguous in every service (no "
     "heading lost in extraction); manifest SHA-256", "contiguous; SHA equal",
     "test_fsw_kit_pus.py::test_standard_clauses_contiguous"),
    ("Book scripts", "S7 analysis/*.json outputs read as data (scripts not run: they write into books/)",
     "equal", "test_fsw_kit_book.py"),
]

NUMBERS = [
    ("Ch. 3", "U of E-3", "0.29", "0.29", "examples/eosat1/eosat1_rate_groups.yaml"),
    ("Ch. 3 / C.2", "Response times RG-A / RG-1 / RG-S", "70 / 190 / 490 ms", "70 / 190 / 490 ms", "same"),
    ("Ch. 3 / C.2", "Liu-Layland bound n = 3 / n = 1000", "0.7798 / 0.6934", "0.7798 / 0.6934", "c2o-fsw_kit bound"),
    ("Ch. 3", "Max C_A for RG-1 / RG-S", "440 / 425 ms", "440 / 425 ms", "eosat1_rate_groups.yaml"),
    ("Ch. 3", "Breakdown factor / U", "3.448 / 0.9999", "3.4483 / 1.0000", "same"),
    ("Ch. 3", "P3.5 responses at k = 2.897", "202.8 / 753.1 / 3881.4 ms", "202.8 / 753.1 / 3881.4 ms", "same"),
    ("Ch. 3", "WE3.2 kick interval / missed kicks / latency", "1130 ms / 25 / 31.13 s",
     "1130 ms / 25 / 31.13 s", "same"),
    ("Ch. 3", "P3.1 U / bound / RTA", "0.80 / 0.7568 / 4, 14, 47, 95 ms", "0.80 / 0.7568 / 4, 14, 47, 95 ms",
     "examples/eosat1/s7_p3_1_four_tasks.yaml"),
    ("Ch. 3 / C.2", "Inversion H none / PIP / IPCP; M none / PIP", "34 / 9 / 9; 25 / 33 ms",
     "34 / 9 / 9; 25 / 33 ms", "examples/eosat1/s7_we3_3_inversion.yaml"),
    ("Ch. 3", "P3.8 (M = 50 ms) H none / PIP", "59 / 9 ms", "59 / 9 ms", "tests"),
    ("Ch. 6 WE6.3", "Commands catalogue / XTCE; parameters 459 in 472 (S7 printed 458 in 471 before the 2026-12 iodine thruster); SIDs without container",
     "220 / 220; 0 missing; 7, 8, 9, 11", "220 / 220; 0 missing; 7, 8, 9, 11",
     "examples/eosat1/eosat1_dictdiff_xtce.yaml"),
    ("Ch. 1, App. A", "TCs, TC services, configured services, S8 functions, S2 devices",
     "220, 14, 15, 120, 48", "220, 14, 15, 120, 48", "examples/eosat1/eosat1_pus_coverage.yaml"),
    ("Ch. 1", "TCs per service", "S2 49, S3 4, S5 2, S6 8, S8 120, S9 2, S11 6, S12 7, S13 4, S15 5, S17 1, S18 5, "
     "S19 5, S20 2", "same", "same"),
    ("App. A", "TC subtypes per service (Table A.1); criticality 5 / 15 / 1 / 199", "as printed", "equal", "same"),
]

FINDINGS = [
    "No disagreement with S7's published numbers. The breakdown utilisation is 1.0000 exactly (harmonic set, "
    "k = 1/0.29 = 3.4483); S7 prints 3.448 / 0.9999 because ch03_rta.py steps k by 0.001. Not an error.",
    "EOSAT-1 uses a TM[8,2] report (PROP_GET_STATUS, PAYLOAD_GET_IMAGE_CATALOG and others answer with it, "
    "tc_catalog.yaml descriptions). ECSS-E-ST-70-41C defines only TC[8,1] in ST[08], and 2 is below the "
    "mission range (>= 128) the catalogue header itself uses for TM[11,128] and TM[13,129]. The S7 volume does "
    "not mention it; reported, not edited. Option: renumber it TM[8,128] or move the reports to ST[03] "
    "diagnostic or ST[20].",
    "XTCE arguments agree with the catalogue fields for all 220 commands once the per-command enumerated "
    "argument types are resolved through the ArgumentTypeSet; WE6.3 compared names only.",
    "The configuration has no report (TM) catalogue, so the TM columns of the coverage matrix are a lower bound "
    "taken from HK structures, event severities and TC descriptions. S1 (request verification) shows no report "
    "for that reason, although the simulator emits TM[1,1] to TM[1,8].",
    "Of the 167 standard TC types in the 14 services EOSAT-1 commands, it uses 42; seven TC types are "
    "mission-specific (>= 128). This is a design statement, not a defect: PUS-C lets a mission pick its "
    "capability sets.",
]


def _table(head, rows) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


def document(results=None) -> str:
    if results is None:
        from .cli import BENCH_DIR
        results = bench.run(bench.load_dir(BENCH_DIR))
    npass = sum(r.passed for r in results)
    out = ["# c2o_fsw_kit validation cases", "",
           f"Generated by `c2o-fsw_kit validate --document` (version {__version__}, Python "
           f"{platform.python_version()}, {date.today().isoformat()}): {npass} of {len(results)} benchmark cases "
           "pass. `pytest tools/fsw_kit/tests` runs the same cases and the independent routes of section 3.", "",
           "Status column: **V** = source read on the date given; **V (inferred)** = read, with one input "
           "reconstructed from printed values (see the note); **closed form** = no external source needed; "
           "**consistency** = agreement with a number a C2O volume already publishes (S7 NUMBERS.md, Appendix A, "
           "Appendix C).", "",
           "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md").rstrip(), "",
           "Notes.", ""]
    for r in results:
        if r.case.note:
            out.append(f"* `{r.case.id}`: {r.case.note}")
    out += ["", "## 2. Methods and their status", "",
            *_table(["Method", "API", "Status", "Benchmark or check"], METHODS), "",
            "A method marked *engineering estimate* carries that label in its output (`labels`) and may not "
            "close a verification item (TOOL_MAP principle 6).", "",
            "## 3. Independent-route checks (tests)", "",
            *_table(["Quantity", "Second route", "Result", "Test"], ROUTES), "",
            "## 4. EOSAT-1 numbers reproduced (books/S7-flight-software)", "",
            *_table(["Where", "Quantity", "S7", "Tool", "Case"], NUMBERS), "",
            "## 5. Findings", ""]
    out += [f"{i}. {f}" for i, f in enumerate(FINDINGS, 1)]
    out += ["", "## 6. Sources checked for this tool", "",
            "* ECSS-E-ST-70-41C (15 April 2016) PDF from ecss.nl, read 2026-12-04; `data/ecss_e_st_70_41c.yaml` "
            "lists its 318 message types (clause 8) with the subservice of clause 6 that specifies each.",
            "* FPP JSON dictionary specification, F Prime documentation (devel), read 2026-12-04.",
            "* Burns and Wellings scheduling slides (Padova RTS 2009, L03-2), read 2026-12-04.",
            "* Chalmers EDA222 Lecture 14 example solutions (2011), read 2026-12-04; task table garbled in the "
            "extracted text, values taken from the printed calculations.",
            "* Wikipedia, Rate-monotonic scheduling, read 2026-12-04 (formulas did not survive extraction; the "
            "printed numbers 0.8284 and 0.81875 and the conclusions did).",
            "* Not verified in this pass: Liu and Layland (1973), Joseph and Pandya (1986), Audsley et al. (1993), "
            "Sha, Rajkumar and Lehoczky (1990), Lehoczky, Sha and Ding (1989) and Bini, Buttazzo and Buttazzo "
            "(2003) are cited for the methods only; no number is taken from them.", ""]
    return "\n".join(out)
