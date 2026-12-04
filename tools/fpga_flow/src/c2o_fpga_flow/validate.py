"""``c2o-fpga_flow validate``: run the benchmark files and write the validation report.

Benchmarks whose method needs an external program that is not installed are reported
as "skipped" (not failed). Each method's status follows TOOL_MAP principle 6: a method
is "validated" when a published open case (status V) passes; otherwise its results
carry the label "engineering estimate".
"""
from __future__ import annotations

import platform
from datetime import date
from pathlib import Path

from ._core import bench, i18n
from . import __version__, toolchain
from .flow import FlowError

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
i18n.register(PKG / "i18n")

# method group -> benchmark entry functions (c2o_fpga_flow.benchfns:<name>)
METHODS = [
    ("tmr", "tmr.r_tmr, r_tmr_time, mttf_tmr", ("tmr_r", "tmr_mttf_ratio")),
    ("tmr_partitioned", "tmr.r_tmr_partitioned, optimum_partitions", ("tmr_partitioned", "tmr_partitioned_optimum")),
    ("edac_word", "edac.ue_rate, mbe_rate, p_ge2", ("mbe_per_day", "p_ge2", "mtbue_years",
                                                    "scrub_campaign_closed_form")),
    ("upset_rate", "seu.upset_rate_per_bit, device_upset_rate, cross_section_per_bit", ("sigma_per_bit",)),
    ("scrub_laws", "seu.simplex_unavailability, tmr_failure_rate, period_for_*", ("p_tmr_config_life",)),
    ("symbol_code", "edac.symbol_code_ue_rate", ()),
    ("stats", "stats.poisson_upper, zero_failure_trials, proportion_*", ("poisson_upper", "zero_failure_trials")),
    ("secded_model", "models.secded_encode, secded_decode", ("secded_codeword",)),
    ("watchdog_model", "models.watchdog_bites", ()),
    ("synth", "flow.synth", ("synth_count",)),
    ("pnr", "flow.pnr, bitstream, icetime", ("pnr_available_logic_cells",)),
    ("simulate", "flow.simulate, extract", ("sim_counter",)),
    ("formal", "flow.formal", ("formal_pass",)),
]

SECOND_ROUTES = [
    "tests/test_fpga_flow_tmr.py: R_TMR against a Monte Carlo of exponential lifetimes (voter, common cause); "
    "MTTF 5/(6 lambda) against numerical integration of R_TMR(t); partitioned TMR at m = 1 equals plain TMR",
    "tests/test_fpga_flow_seu.py: P(TMR defeated) against the Monte Carlo of the renewal process; "
    "simplex unavailability L_e T/2 against a Monte Carlo of outages; limiting cases (T -> 0, G large)",
    "tests/test_fpga_flow_edac.py: exact Poisson P(>=2) against x^2/2 and a Monte Carlo; SEC-DED word model "
    "against the symbol-code formula with 1-bit symbols; max scrub period exact against approximate",
    "tests/test_fpga_flow_stats.py: Poisson upper limit by bisection against chi-square/2 (scipy); "
    "zero-failure n against the rule of three",
    "tests/test_fpga_flow_models.py: SEC-DED codec exhaustive single and double errors; watchdog model "
    "against the closed-form bite times",
    "tests/test_fpga_flow_flow.py: nextpnr Fmax against the icetime static estimate (IceStorm); FF counts "
    "against ceil(log2 states); HDL simulations against the Python reference models",
    "tests/test_fpga_flow_eosat1.py: every EOSAT-1 example against the S6 analysis results "
    "(results_ch11_scrub.json, ch08_mitigation.out.json, results_ch12.json)",
]


def run_benchmarks(directory: str | Path = BENCH_DIR) -> list[dict]:
    out = []
    for c in bench.load_dir(directory):
        try:
            r = c.run()
            out.append({"case": c, "value": r.value, "status": "pass" if r.passed else "FAIL",
                        "tolerance": r.tolerance_text})
        except (toolchain.ToolNotFound, FileNotFoundError) as exc:
            out.append({"case": c, "value": None, "status": "skipped", "reason": str(exc),
                        "tolerance": ""})
        except FlowError as exc:
            out.append({"case": c, "value": None, "status": "FAIL", "reason": str(exc), "tolerance": ""})
    return out


def method_status(results: list[dict]) -> list[dict]:
    rows = []
    for key, funcs, entries in METHODS:
        mine = [r for r in results if r["case"].method.split(":")[-1] in entries]
        published = [r for r in mine if r["case"].status == "V"]
        if any(r["status"] == "FAIL" for r in mine):
            st = "FAIL"
        elif published and all(r["status"] == "pass" for r in published):
            st = "validated"
        elif mine and all(r["status"] == "skipped" for r in mine):
            st = "not run"
        elif key in ("synth", "pnr", "simulate", "secded_model", "watchdog_model", "formal"):
            st = "checked"
        else:
            st = "estimate"
        rows.append({"key": key, "functions": funcs, "benchmarks": [r["case"].id for r in mine], "status": st})
    return rows


def _t(key, lang, **kw):
    return i18n.t(f"fpga_flow.{key}", lang, **kw)


def render(results: list[dict], lang: str | None = None) -> str:
    n_pass = sum(r["status"] == "pass" for r in results)
    n_skip = sum(r["status"] == "skipped" for r in results)
    L = [f"# {_t('val.title', lang)}", "",
         _t("val.intro", lang, date=date.today().isoformat(), py=platform.python_version(),
            version=__version__, n=len(results), passed=n_pass, skipped=n_skip), "",
         _t("val.status_legend", lang), "",
         f"## 1. {_t('val.s1', lang)}", "",
         f"| {_t('val.col.case', lang)} | {_t('val.col.expected', lang)} | {_t('val.col.computed', lang)} | "
         f"{_t('val.col.tolerance', lang)} | {_t('val.col.result', lang)} | {_t('val.col.source', lang)} |",
         "|---|---|---|---|---|---|"]
    for r in results:
        c = r["case"]
        unit = f" {c.output_unit}" if c.output_unit else ""
        src = f"{c.citation} ({c.status}, {c.date_checked})"
        if c.url:
            src += f" <{c.url}>"
        val = "-" if r["value"] is None else f"{r['value']:.6g}{unit}"
        res = {"pass": _t("md.pass", lang), "FAIL": _t("md.fail", lang),
               "skipped": _t("val.skipped", lang)}[r["status"]]
        cells = [c.title, f"{c.expected:g}{unit}", val, r["tolerance"], res, src]
        L.append("| " + " | ".join(str(x).replace("|", "\\|") for x in cells) + " |")
    L += ["", f"## 2. {_t('val.s2', lang)}", "",
          f"| {_t('val.col.method', lang)} | {_t('val.col.functions', lang)} | {_t('val.col.benchmarks', lang)} | "
          f"{_t('val.col.status', lang)} |", "|---|---|---|---|"]
    for m in method_status(results):
        L.append(f"| {_t('method.' + m['key'], lang)} | `{m['functions']}` | {', '.join(m['benchmarks']) or '-'} | "
                 f"{_t('val.st.' + m['status'], lang)} |")
    L += ["", f"## 3. {_t('val.s3', lang)}", ""] + [f"- {s}" for s in SECOND_ROUTES]
    L += ["", f"## 4. {_t('val.s4', lang)}", "",
          f"| {_t('col.program', lang)} | {_t('col.build', lang)} | {_t('col.version', lang)} | "
          f"{_t('col.licence', lang)} |", "|---|---|---|---|"]
    for row in toolchain.report():
        L.append(f"| {row['program']} | {row['build']} | {row['version']} | {row['licence']} |")
    L += ["", f"## 5. {_t('val.s5', lang)}", "", _t("val.unverified", lang), ""]
    return "\n".join(L)
