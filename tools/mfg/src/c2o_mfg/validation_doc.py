"""``c2o-mfg validate --document``: writes the whole of VALIDATION.md from live runs."""
from __future__ import annotations

import platform
import shutil
import subprocess
from datetime import date
from pathlib import Path

import numpy
import scipy

from . import __version__
from ._core import bench
from .cases import run_case

ROOT = Path(__file__).resolve().parents[2]
EX = ROOT / "examples" / "eosat1"

ROUTES = [
    ("Mass roll-up", "recursive tree vs flat leaf sum (x extended quantity) vs the tcs.yaml nodes read directly as YAML",
     "1e-9 kg", "test_mfg_bom.py::test_eosat1_mass_three_routes"),
    ("Harness wire length and connector count", "importer vs hand sum over the wire list", "exact",
     "test_mfg_bom.py::test_harness_import_matches_hand_sum"),
    ("KiCad board BOM", "intermediate-netlist XML written by kicad-cli (external GPL program) vs the CSV route",
     "identical lines", "test_mfg_kicad.py::test_xml_and_csv_routes_agree"),
    ("Distribution quantiles and moments", "closed form / scipy vs 400 000 samples (normal, lognormal, triangular, "
     "uniform, beta-PERT)", "0.4 % (quantiles), 0.2 % (mean)", "test_mfg_dist.py::test_quantiles_and_moments_against_sampling"),
    ("Cost percentiles", "BOM-derived lines vs D2's WBS lines vs D2's cached run (baseline_results.json)", "1e-9 kCAD",
     "test_mfg_cost.py::test_two_routes_reproduce_d2_exactly"),
    ("Cost mean and sd", "Monte Carlo vs method of moments", "4 standard errors; sd 1 %",
     "test_mfg_cost.py::test_monte_carlo_against_moments"),
    ("Correlated cost (Gaussian copula)", "Monte Carlo sd vs analytic sd with rho = 0, 0.3, 0.8", "1 %",
     "test_mfg_cost.py::test_copula_correlation_against_analytic_sd"),
    ("SpaceCDF Phase A limiting case", "SpaceCDF cost_engine.monte_carlo (lognormal per WBS leaf) vs this tool",
     "0.3 %", "test_mfg_cost.py::test_spacecdf_phase_a_limiting_case"),
    ("CPM duration and float", "forward/backward pass vs enumeration of every path, 40 random networks", "exact",
     "test_mfg_schedule.py::test_cpm_equals_path_enumeration_on_random_networks"),
    ("Working-day calendar", "add() and between() are inverse; plan start/finish counted back", "exact",
     "test_mfg_schedule.py::test_calendar_inverse_and_weekends"),
    ("Order-by dates and float", "order-by + P80 lead + transit = need date; float from status date and from "
     "expected arrival", "whole days", "test_mfg_procure.py::test_eosat1_plan_passes_and_is_consistent"),
    ("As-built mass", "roll-up with measured item masses vs designed roll-up + sum of measured deltas", "1e-12 kg",
     "test_mfg_asbuilt.py::test_as_built_mass_two_routes"),
    ("Evidence hand-over", "file read back by se_trace's own loader (c2o_se_trace.model.load_evidence)",
     "same records", "test_mfg_handover.py::test_evidence_file_loads_in_se_trace"),
    ("CycloneDX export", "validated against the CycloneDX 1.6 JSON schema by cyclonedx-python-lib (Apache-2.0)",
     "no error", "test_mfg_handover.py::test_cyclonedx_validates_against_the_1_6_schema"),
]


def _version(cmd: list[str]) -> str:
    exe = shutil.which(cmd[0])
    if not exe:
        return "not installed (tests skip)"
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip().splitlines()[0]
    except Exception:  # noqa: BLE001
        return "installed, version unknown"


def _cdx_version() -> str:
    try:
        from importlib.metadata import version
        return version("cyclonedx-python-lib")
    except Exception:  # noqa: BLE001
        return "not installed (test skips)"


def document(bench_dir: Path) -> str:
    results = bench.run(bench.load_dir(bench_dir))
    out = ["# c2o_mfg validation cases", "",
           f"Written by `c2o-mfg validate --document` (c2o-mfg {__version__}) on {date.today().isoformat()} with "
           f"Python {platform.python_version()}, numpy {numpy.__version__}, scipy {scipy.__version__}.",
           f"External programs: kicad-cli {_version(['kicad-cli', 'version'])} (GPL-3.0, run as a separate "
           f"process by one test only); cyclonedx-python-lib {_cdx_version()} (Apache-2.0, tests only).", "",
           "Status column: **V** = source read and confirmed on the date given; **consistency** = agreement with a "
           "number another C2O volume already publishes (D1, D2, V1 NUMBERS or their analysis scripts); "
           "**closed form** = no source needed.", "",
           "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md").rstrip(), "",
           "Notes.", "",
           "* The Wikipedia PERT network gives 19.50 work days from the unrounded expected times "
           "(4 + 3 x 31/6); the article prints 19.51 because it adds the rounded values 4.00 + 5.17 + 5.17 + 5.17.",
           "* The cost benchmarks reproduce D2's Monte Carlo draw for draw (same seed, same numpy calls, same line "
           "order), so the tolerance only covers the rounding of the printed values.",
           "* Methods without a V benchmark: the procurement order-by arithmetic and the beta-PERT lead-time "
           "quantiles (checked by sampling only). Their NUMBERS rows are written as kind `estimated` "
           "(engineering estimate) and may not close a verification item on their own.", "",
           "## 2. Independent-route checks (tests)", "",
           "| # | Quantity | Check | Agreement | Test |", "|---|---|---|---|---|"]
    for i, (q, c, a, t) in enumerate(ROUTES, 1):
        out.append(f"| {i} | {q} | {c} | {a} | `{t}` |")
    out += ["", "## 3. EOSAT-1 results", "", "| Case | Result | Value | Source of the inputs |", "|---|---|---|---|"]
    rows = [
        ("eosat1_bom_pfm.yaml", lambda d: f"{d['mass_kg']:.3f} kg dry; {d['cost_point']:.0f} kCAD hardware; "
         f"{len(d['cidl'])} CI occurrences", "tcs.yaml nodes, D2 X-01/X-06/X-08a"),
        ("eosat1_cost.yaml", lambda d: f"P50 {d['percentiles']['P50']:.0f}, P70 {d['percentiles']['P70']:.0f}, "
         f"P80 {d['percentiles']['P80']:.0f} kCAD; point 2108 at P{d['point_percentile']:.0f}", "D2 X-06"),
        ("eosat1_ait_schedule.yaml", lambda d: f"{d['duration']:g} working days, {d['start']} to {d['finish']} "
         f"({d['margin_wd']} d margin to AR)", "V1 Table 4.3, D2 X-07"),
        ("eosat1_procurement.yaml", lambda d: f"{len(d['items'])} items, smallest float "
         f"{min(i['float_d'] for i in d['items']):+.0f} d, late: {', '.join(d['late']) or 'none'}",
         "lead times: engineering estimates (D1 §13.1.2)"),
        ("eosat1_traveller_harness.yaml", lambda d: f"{d['counts']['steps']} steps, {d['counts']['MIP']} MIP, "
         f"{d['hours']:.2f} h, complete {d['complete']}", "D4 Table 13.5, PA-05"),
        ("eosat1_asbuilt_pfm.yaml", lambda d: f"{len(d['discrepancies'])} discrepancies (all covered); as-built "
         f"{d['as_built_mass_kg']:.3f} kg vs measured {d['measured_mass_kg']:.3f} kg", "teaching data"),
        ("eosat1_handover_pfm.yaml", lambda d: f"{len(d['integration']['items'])} CIs ready; EIDP "
         f"{sum(e['status'] != 'missing' for e in d['eidp'])}/18; evidence "
         + ", ".join(f"{e['requirement']} {e['result']}" for e in d['evidence']), "ECSS-Q-ST-20C Rev.2 Annex B"),
    ]
    for f, fmt, src in rows:
        r = run_case(EX / f)
        out.append(f"| `{f}` | {'pass' if r.passed else 'FAIL'} | {fmt(r.data)} | {src} |")
    out += ["", "## 4. Sources read for this tool", "",
            "* ECSS-M-ST-40C Rev.1 (6 March 2009), PDF from ecss.nl, read 2026-12-04: Annex A-L titles, Annex D "
            "(ABCL) clause D.2.1 <3>a-b, clauses 4.3.4.2 and 5.3.3.3b (`data/ecss_m_st_40c_r1_abcl.yaml`).",
            "* ECSS-Q-ST-20C Rev.2 (1 February 2018) Annex B, 18 EIDP items, as verified by D4 on 2026-12-01 "
            "(`data/ecss_q_st_20c_r2_eidp.yaml`).",
            "* KiCad 9 command-line reference (docs.kicad.org), read 2026-12-04: `sch export bom` default fields "
            "`Reference,Value,Footprint,${QUANTITY},${DNP}` and labels `Refs,Value,Footprint,Qty,DNP`; "
            "`sch export netlist --format kicadxml`.",
            "* CycloneDX hardware use case (cyclonedx.org), read 2026-12-04: component type `device` and the "
            "`cdx:device` property namespace (serialNumber, lotNumber, quantity).",
            "* ERPNext BOM documentation (docs.frappe.io), read 2026-12-04: multi-level BOM concepts only; "
            "no code used.", ""]
    return "\n".join(out)
