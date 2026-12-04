"""VALIDATION.md for this package, written by ``c2o-harness validate --document``.

Section 1 is the live benchmark table; section 3 runs the EOSAT-1 examples; the other
sections list the independent-route checks in the tests, the findings, the external
program and the values still to confirm.
"""
from __future__ import annotations

import platform
from datetime import date

from . import __version__, data
from . import wireviz as wv
from ._core import bench

ROUTES = [
    ("Copper resistance and mass, AWG 20-28", "NIST HB100 Tables 11-12 values and printed diameters typed into the test",
     "rel. 4e-3", "test_harness_wire.py::test_astm_diameter_resistance_and_mass_against_nist_tables"),
    ("Unrounded AWG law", "books/S3 N10.8 values at 20 C and 60 C", "equal to 0.1 mohm/m",
     "test_harness_wire.py::test_unrounded_law_matches_the_books"),
    ("ECSS single-wire current", "bisection on the heat balance (separate code) returns the wire temperature",
     "1e-6 K", "test_harness_wire.py::test_ecss_single_wire_current_is_the_heat_balance_root"),
    ("MSFC bundle rule", "hand values; both branches equal at N = 15", "exact",
     "test_harness_wire.py::test_msfc_bundle_rule_by_hand"),
    ("Contact adjacency", "Micro-D insert geometry (1.27 mm pitch, 1.09 mm rows) built in the test", "equal for all 7 sizes",
     "test_harness_connectors.py::test_index_neighbours_equal_geometric_neighbours"),
    ("Pin allocation rules", "geometric checker on 12 random request sets; smaller size refused", "no violation",
     "test_harness_connectors.py::test_random_allocations_obey_the_rules"),
    ("Shortest trunk path", "enumeration of every simple path on random graphs", "rel. 1e-12",
     "test_harness_routing.py::test_dijkstra_equals_brute_force"),
    ("Routed length", "L-shaped trunk by hand; straight-line lower bound on 200 random pairs", "exact / bound holds",
     "test_harness_routing.py::test_l_shaped_trunk_by_hand"),
    ("S3 Table 10.2", "books/S3 analysis/ch10_harness.py imported read-only", "rel. 1e-12",
     "test_harness_lines.py::test_s3_example_reproduces_table_10_2"),
    ("D4 Table 13.4 and derating", "books/D4 analysis/ch13_harness.py imported read-only", "rel. 1e-12, same lines over the rating",
     "test_harness_lines.py::test_d4_example_reproduces_table_13_4"),
    ("Conductor count", "count from the net list of the case file", "equal (69)",
     "test_harness_case.py::test_conductor_count_from_the_net_list"),
    ("Drop and conductor mass", "I R' L summed by hand; NIST Table 12 kg/km x length", "rel. 1e-12 / 5e-3",
     "test_harness_case.py::test_drop_and_conductor_mass_by_hand"),
    ("Total routed length", "WireViz 0.4.1 BOM (external GPL program): quantity x wire count", "within 0.01 m",
     "test_harness_case.py::test_wireviz_bom_is_a_second_route_for_lengths"),
    ("AIT test counts and DWV level", "formulas from NASA-STD-8739.4A 18.3 and V1-X19", "exact",
     "test_harness_case.py::test_ait_tables_counts_levels_and_continuity"),
    ("SpaceCDF Phase A", "heritage_mass.py MASS_FRACTIONS read with ast: 5 % x 12 kg", "0.60 kg; bottom-up fits inside",
     "test_harness_case.py::test_spacecdf_phase_a_allocation"),
]

FINDINGS = [
    ("H-F1", "books/S3 §10.3.3 places supply and return contacts adjacent to keep the loop small; "
     "ECSS-Q-ST-30-11C Rev.2 cl. 6.11.3a asks for at least one unassigned contact between power and "
     "return. The tool follows ECSS and keeps the return on the nearest legal contact.", "S3"),
    ("H-F2", "books/D4 Table 13.4 uses 12 W for the AOCS line (simulation.yaml line_power_w); aocs.yaml "
     "FINE_POINT draws 15 W, which S3 Table 10.2 uses. At the 26.5 V shed level the worst current is "
     "0.566 A, not 0.453 A; trip/worst falls from 1.77 to 1.41.", "D4"),
    ("H-F3", "books/D4 §13.7.5 computes 24 AWG at 78.4 mohm/m from a 0.22 mm2 section; AWG 24 is "
     "0.205 mm2 (ASTM B258), 84.2 mohm/m (NIST HB100 Table 11). The cooler drop is 45 mV, not 42 mV.", "D4"),
    ("H-F4", "books/V1 C8.8 prints 39 mV; 0.458 A x 84.0 mohm/m x 1.0 m is 38.5 mV.", "V1"),
    ("H-F5", "The books use the unrounded AWG law; NIST HB100 tables use the ASTM B258 diameters "
     "rounded to 0.1 mil, up to 0.8 % more resistance (AWG 26: 135 against 133.9 ohm/km). "
     "The tool defaults to ASTM B258; the book examples set awg_diameter: formula.", "S3, D4, V1"),
    ("H-F6", "EOSAT-1 harness case: the payload trip (2.5 A) and the OBC trip (2.0 A) are above the "
     "1.53 A derated current of 24 AWG 150 C wire in the routed bundles (N = 25 and 29), "
     "confirming D4-DR-13 with routed bundle counts.", "D4, S3"),
    ("H-F7", "EOSAT-1 harness case: the nadir S-band feed runs 0.55 m from a transceiver in the avionics "
     "stack to the -Z patch, 0.75 dB against the 0.5 dB of S8 extension E4. The patches are 0.366 m "
     "apart, so E10's '< 0.3 m runs' needs the transceiver near the body centre.", "S8, S1"),
    ("H-F8", "books/V1 Table 8.1 terminates shields at one end; ECSS-E-ST-50-14C asks for both ends to "
     "structure on ASM, BDM, HPC and LPC wiring (5.2.2.3, 6.1.2.3, 7.1.6, 7.2.4). The tool reports "
     "the difference per net; the EOSAT-1 case has no shielded discrete interface.", "V1, S8"),
    ("H-F9", "Bottom-up harness mass 0.15 kg (1.3 % of 12 kg) against the SpaceCDF Phase A heritage "
     "allocation 0.60 kg (5 %) and the books/D1 3-7 % range. The bottom-up omits the array, SADA and "
     "battery-to-PDM harness and the stack connectors.", "D1, SpaceCDF"),
]


def _eosat1_numbers() -> list[tuple]:
    from .benchfns import d4_table_13_4, s3_we10_2
    rows = [
        ("S3 N10.10", "Drop, propulsion line, AWG 28 (Table 10.2)", "115.0 mV", f"{s3_we10_2('prop.drop_mV_awg28'):.1f} mV",
         "examples/eosat1/s3_we10_2_drop.yaml"),
        ("S3 N10.11", "Total loss at worst currents, AWG 26 / 28", "0.154 / 0.245 W",
         f"{s3_we10_2('total_loss_W_awg26'):.3f} / {s3_we10_2('total_loss_W_awg28'):.3f} W", "same"),
        ("S3 N10.1", "Trip / worst current, AOCS and propulsion", "1.28, 1.37",
         f"{s3_we10_2('aocs_wheels.trip_over_worst'):.2f}, {s3_we10_2('prop.trip_over_worst'):.2f}", "same"),
        ("D4 T13.4", "Worst line current (FPA cooler at 27.8 V)", "0.540 A", f"{d4_table_13_4('fpa_cooler.current_A'):.3f} A",
         "examples/eosat1/d4_pdm_bundle.yaml"),
        ("D4 T13.4", "Trip / I28 payload; trip / worst propulsion", "12.73; 1.49",
         f"{d4_table_13_4('payload.trip_over_ref'):.2f}; {d4_table_13_4('prop.trip_over_worst'):.2f}", "same"),
        ("D4 T13.2", "24 AWG, N = 18, 200 / 150 C wire", "2.35 / 1.53 A",
         f"{d4_table_13_4('bundle.derated_A_200C'):.2f} / {d4_table_13_4('bundle.derated_A_150C'):.2f} A", "same"),
        ("V1 C8.7", "AWG 24 copper, rho 1.72e-8", "84.0 mohm/m", "84.0 mohm/m", "benchmarks/v1-c8-7-awg24.yaml"),
    ]
    try:
        from .cases import run_harness
        from .benchfns import EXAMPLES
        r = run_harness(EXAMPLES / "eosat1_harness.yaml")
        t, m, a = r.data["totals"], r.data["mass"], r.ait
        rows += [
            ("new", "EOSAT-1 harness: units / nets / conductors / shields / connectors", "-",
             f"{t['units']} / {t['nets']} / {t['conductors']} / {t['shields']} / {t['connectors']}",
             "examples/eosat1/eosat1_harness.yaml"),
            ("new", "Total routed conductor length; largest bundle", "-",
             f"{t['wire_length_m']:.2f} m; N = {t['max_bundle']}", "same"),
            ("new", "Harness mass (engineering estimate)", "-", f"{m['total_kg']:.3f} kg", "same"),
            ("new", "Worst power drop / allocation", "-", f"{t['worst_drop_fraction_of_allocation']:.2f}", "same"),
            ("new", "Harness test rows: continuity / DWV / IR / bond / isolation", "-",
             " / ".join(str(a["counts"].get(k, 0)) for k in ("continuity", "dwv", "ir", "bond", "isolation")), "same"),
            ("new", "DWV test level", "-", f"{a['dwv_V']:.0f} V dc [TO CONFIRM]", "same"),
        ]
    except Exception as exc:      # pragma: no cover - only without a C2O checkout
        rows.append(("new", "EOSAT-1 harness case", "-", f"not run: {exc}", ""))
    return rows


def _to_confirm() -> list[tuple]:
    out = []
    for name in ("derating.yaml", "parts.yaml", "tests.yaml"):
        doc = data.load(name)

        def walk(x, path):
            if isinstance(x, dict):
                if x.get("status") in ("C", "estimate"):
                    out.append((name, path, x.get("status"), x.get("source", x.get("note", ""))))
                for k, v in x.items():
                    walk(v, f"{path}.{k}" if path else str(k))
        walk(doc, "")
    return out


def document(results) -> str:
    import numpy
    lines = ["# c2o_harness validation cases", "",
             f"Written by `c2o-harness validate --document` (c2o_harness {__version__}) on "
             f"{date.today().isoformat()} with Python {platform.python_version()}, numpy {numpy.__version__}.", "",
             "Status column: **V** = source read and confirmed on the date given; **consistency** = agreement "
             "with a number a C2O volume already publishes; **closed form** = no external source needed.", "",
             "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md"),
             "Notes.",
             "* ECSS-Q-ST-30-11C Rev.2 Tables C-3 and C-4 print the single-wire currents cut (not rounded) "
             "to 0.1 A: every one of the 17 computed values lies in [printed, printed + 0.1). The 6.32.4b "
             "formula is an image in the PDF; the tool's form was rebuilt from the clause's variable list and "
             "these 17 values confirm it.",
             "* NIST tables use the ASTM B258 diameters (rounded to 0.1 mil); the S3, D4 and V1 cases use the "
             "unrounded law as the books do (finding H-F5).", "",
             "## 2. Independent-route checks (tests)", "",
             "| # | Quantity | Second route | Agreement | Test |", "|---|---|---|---|---|"]
    for i, (q, how, agree, test) in enumerate(ROUTES, 1):
        lines.append(f"| {i} | {q} | {how} | {agree} | `{test}` |")
    lines += ["", "## 3. EOSAT-1 numbers", "",
              "| Volume number | Quantity | Value in the volume | Tool | Case |", "|---|---|---|---|---|"]
    for row in _eosat1_numbers():
        lines.append("| " + " | ".join(row) + " |")
    lines += ["", "## 4. Findings for the volume owners", "", "| Id | Finding | Owner |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in FINDINGS]
    ver = "not installed here"
    if wv.available():
        from ._core import external
        try:
            ver = external.run_external(["wireviz", "--version"], version_args=None).stdout.strip()
        except Exception:     # pragma: no cover
            ver = "found, version not read"
    lines += ["", "## 5. External programs", "",
              "| Program | Licence | Use | Version found |", "|---|---|---|---|",
              f"| WireViz | GPL-3.0 | run as an external program on the generated YAML (drawing, BOM) | {ver} |",
              "| Graphviz `dot` | EPL-1.0 | called by WireViz | (system package) |", "",
              "## 6. Values still to confirm or estimated", "",
              "| File | Key | Status | Source |", "|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in _to_confirm()]
    lines.append("")
    return "\n".join(lines)
