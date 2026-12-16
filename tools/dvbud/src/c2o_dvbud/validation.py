"""VALIDATION.md writer: ``c2o-dvbud validate --report md --write VALIDATION.md``.

Section 1 runs the benchmark files; section 3 re-runs the EOSAT-1 example cases and compares
them with the numbers books/S5 publishes. Sections 2, 4 and 5 list the independent-route
tests, the disagreements found and the sources not verified.
"""
from __future__ import annotations

import platform
import re
from datetime import date
from pathlib import Path

from . import __version__
from ._core import bench
from .benchfns import _case

TESTS = Path(__file__).resolve().parents[2] / "tests"


def _p(path: str):
    def get(d):
        obj = d
        for part in path.split("/"):
            obj = obj[int(part)] if isinstance(obj, list) else obj[part]
        return float(obj)
    return get


# The S5 rows reproduce the numbers S5 printed for the FORMER monopropellant module
# (kept as a teaching case until the S5 iodine pass); the iodine baseline is
# eosat1_budget.yaml, checked in tests/test_dvbud_eosat1_book.py.
B, BD, D, N = ("s5_former_monoprop_budget.yaml", "s5_former_monoprop_blowdown.yaml",
               "eosat1_disposal.yaml", "eosat1_natural_decay.yaml")
DF = "s5_former_monoprop_disposal.yaml"

#: (S5 number, quantity, value in the volume, unit, case, getter, tolerance)
EOSAT1_ROWS = [
    ("H2a / 10-5", "dv capability, mean Isp 208 s", 66.88, "m/s", B, _p("capability/mean_isp/capability_m_s"), 0.005),
    ("H2b / 10-6", "dv capability, blow-down integrated", 65.79, "m/s", B, _p("capability/blowdown/capability_m_s"), 0.005),
    ("10-7", "dv capability to the 5 g floor", 64.99, "m/s", B, _p("capability/blowdown_floor/capability_m_s"), 0.005),
    ("H3a / 10-1", "drag make-up, design density", 7.557, "m/s per yr", B, _p("drag/makeup_m_s_per_yr"), 0.0005),
    ("10-2", "drag acceleration", 2.395e-7, "m/s2", B, _p("drag/a_D_m_s2"), 5e-11),
    ("10-3", "deterministic subtotal", 55.53, "m/s", B, _p("subtotal_m_s"), 0.005),
    ("H5a / 10-4", "total required with margins", 64.14, "m/s", B, _p("total_m_s"), 0.005),
    ("10-8", "margin, mean Isp", 2.74, "m/s", B, _p("capability/mean_isp/margin_m_s"), 0.005),
    ("10-8", "margin, blow-down", 1.64, "m/s", B, _p("capability/blowdown/margin_m_s"), 0.005),
    ("10-8", "margin, blow-down to the floor", 0.84, "m/s", B, _p("capability/blowdown_floor/margin_m_s"), 0.005),
    ("10-9", "active-phase propellant with margins", 0.145, "kg", B,
     lambda d: 0.400 - d["propellant_check"]["burns"][5]["m_p_before_kg"], 0.0005),
    ("10-10", "disposal propellant (six burns)", 0.211, "kg", B,
     lambda d: sum(b["used_kg"] for b in d["propellant_check"]["burns"][5:11]), 0.0005),
    ("10-11", "left after the disposal margin share", 0.0103, "kg", B, _p("propellant_check/left_kg"), 0.00005),
    ("13-1", "propellant volume", 322.6, "cm3", BD, _p("system/v_prop_cm3"), 0.05),
    ("13-1", "initial ullage", 237.4, "cm3", BD, _p("system/v_ullage_cm3"), 0.05),
    ("13-2", "blow-down ratio", 2.36, "-", BD, _p("system/blowdown_ratio"), 0.005),
    ("13-2", "end pressure, isothermal", 9.33, "bar", BD, _p("system/p_end_bar"), 0.005),
    ("12-1", "capability, BOL Isp", 70.7, "m/s", BD, _p("system/dv_bol_isp"), 0.05),
    ("12-3", "capability, EOL Isp", 63.0, "m/s", BD, _p("system/dv_eol_isp"), 0.05),
    ("12-4 / H2c", "total impulse, mean Isp", 816, "N s", BD, _p("system/total_impulse_mean_isp_Ns"), 0.5),
    ("12-5", "total impulse, blow-down", 803, "N s", BD, _p("system/total_impulse_blowdown_Ns"), 0.5),
    ("12-6 / H2c", "firing time, blow-down", 4055, "s", BD, _p("system/firing_time_s"), 0.5),
    ("13-7", "mean thrust", 0.198, "N", BD, _p("system/mean_thrust_N"), 0.0005),
    ("13-7", "mass-averaged Isp", 204.6, "s", BD, _p("system/mass_averaged_isp_s"), 0.05),
    ("12-9", "mass flow at BOL", 0.153e-3, "kg/s", BD, _p("system/mdot_bol_kg_s"), 0.0005e-3),
    ("9-20", "disposal burn 1 duration", 329.1, "s", BD, _p("sequence/0/t"), 0.05),
    ("9-21", "disposal burn 6 duration", 449.5, "s", BD, _p("sequence/5/t"), 0.05),
    ("9-22", "propellant left after disposal", 0.0436, "kg", BD, _p("sequence/5/m_p_after"), 0.00005),
    ("13-9", "first disposal burn propellant", 34.8e-3, "kg", BD, _p("sequence/0/used"), 0.05e-3),
    ("9-5", "a + 1 km burn, BOL, constant thrust", 20.7, "s", BD, _p("burn_times/0/t_constant_mass_s"), 0.05),
    ("9-5", "a + 1 km burn, BOL, blow-down", 20.8, "s", BD, _p("burn_times/0/t_blowdown_s"), 0.05),
    ("9-7", "planner 0.85 m/s burn, blow-down", 32.2, "s", BD, _p("burn_times/1/t_blowdown_s"), 0.05),
    ("11-3", "CAM 29.4 mm/s burn, BOL", 1.10, "s", BD, _p("burn_times/2/t_constant_mass_s"), 0.005),
    ("13-4", "N2 pressurant mass", 6.00, "g", BD, _p("gas/pressurant_mass_g"), 0.005),
    ("13-5", "stored gas energy", 1306, "J", BD, _p("gas/energy_bol_J"), 0.5),
    ("13-8", "adiabatic end pressure", 6.62, "bar", BD, _p("gas/p_end_adiabatic_bar"), 0.005),
    ("13-8", "adiabatic end gas temperature", -65.2, "degC", BD, _p("gas/t_end_adiabatic_C"), 0.05),
    ("13-8", "adiabatic end thrust", 0.099, "N", BD, _p("gas/thrust_end_adiabatic_N"), 0.0005),
    ("H4a / 15-1", "disposal dv 513 -> 390 km perigee", 34.32, "m/s", D, _p("propulsive/dv_m_s"), 0.005),
    ("15-1", "per burn (six)", 5.720, "m/s", DF, _p("propulsive/per_burn_m_s"), 0.0005),
    ("15-1", "linearised", 33.94, "m/s", D, _p("propulsive/dv_linear_m_s"), 0.005),
    ("15-2", "direct re-entry (perigee 50 km)", 133.4, "m/s", D, _p("propulsive/dv_direct_reentry_50km_m_s"), 0.05),
    ("Ch 5 L1", "natural lifetime 513 km, exponential mean", 4.95, "yr", N, _p("natural/lifetime_yr/exp_mean"), 0.005),
    ("Ch 5 L1", "natural lifetime 513 km, exponential x 0.35", 14.15, "yr", N, _p("natural/lifetime_yr/exp_min"), 0.005),
    ("Ch 5 L3", "natural, NRLMSIS F10.7 200", 2.41, "yr", N, _p("natural/lifetime_yr/msis_F200"), 0.005),
    ("Ch 5 L3", "natural, NRLMSIS F10.7 140", 5.45, "yr", N, _p("natural/lifetime_yr/msis_F140"), 0.005),
    ("Ch 5 L3", "natural, NRLMSIS F10.7 70", 29.23, "yr", N, _p("natural/lifetime_yr/msis_F70"), 0.005),
    ("Ch 5 L4", "natural, cycle 26 strong", 8.50, "yr", N, _p("natural/lifetime_yr/cycle_strong"), 0.005),
    ("Ch 5 L4", "natural, cycle 26 nominal", 9.60, "yr", N, _p("natural/lifetime_yr/cycle_nominal"), 0.005),
    ("Ch 5 L4", "natural, cycle 26 weak", 12.17, "yr", N, _p("natural/lifetime_yr/cycle_weak"), 0.005),
    ("Ch 5 L6", "513 x 390 km, exponential mean", 1.46, "yr", N, _p("propulsive/residual_lifetime_yr/exp_mean"), 0.005),
    ("Ch 5 L6", "513 x 390 km, exponential x 0.35", 4.17, "yr", N, _p("propulsive/residual_lifetime_yr/exp_min"), 0.005),
    ("15-3", "513 x 390 km from 2028.63, exponential mean", 1.46, "yr", D, _p("propulsive/residual_lifetime_yr/exp_mean"), 0.005),
    ("15-4", "513 x 390 km, exponential x 0.35", 4.18, "yr", D, _p("propulsive/residual_lifetime_yr/exp_min"), 0.015),
    ("15-5", "513 x 390 km, NRLMSIS F10.7 140", 1.68, "yr", D, _p("propulsive/residual_lifetime_yr/msis_F140"), 0.015),
    ("15-6", "513 x 390 km, cycle nominal", 4.94, "yr", D, _p("propulsive/residual_lifetime_yr/cycle_nominal"), 0.015),
    ("15-6", "513 x 390 km, cycle weak", 5.20, "yr", D, _p("propulsive/residual_lifetime_yr/cycle_weak"), 0.015),
    ("15-6", "natural from 2028.63, cycle nominal", 8.62, "yr", D, _p("natural/lifetime_yr/cycle_nominal"), 0.015),
    ("15-6", "natural from 2028.63, cycle weak", 15.04, "yr", D, _p("natural/lifetime_yr/cycle_weak"), 0.015),
    ("15-7", "513 x 390 km, NRLMSIS F10.7 70", 6.59, "yr", D, _p("propulsive/residual_lifetime_yr/msis_F70"), 0.015),
    ("15-8", "perigee for 5 yr, exponential x 0.35", 405.7, "km", D, _p("propulsive/perigee_for_target/exp_min/perigee_km"), 0.2),
    ("15-8", "its dv", 29.90, "m/s", D, _p("propulsive/perigee_for_target/exp_min/dv_m_s"), 0.05),
    ("15-8", "perigee for 5 yr, NRLMSIS F10.7 140", 502.4, "km", D, _p("propulsive/perigee_for_target/msis_F140/perigee_km"), 0.2),
    ("15-8", "perigee for 5 yr, NRLMSIS F10.7 70", 371.6, "km", D, _p("propulsive/perigee_for_target/msis_F70/perigee_km"), 0.2),
    ("15-8", "perigee for 5 yr, cycle nominal", 392.1, "km", D, _p("propulsive/perigee_for_target/cycle_nominal/perigee_km"), 0.2),
    ("15-8", "perigee for 5 yr, cycle weak", 385.2, "km", D, _p("propulsive/perigee_for_target/cycle_weak/perigee_km"), 0.2),
    ("15-16", "sail factor 0.38, exponential mean", 0.43, "yr", D, _p("sail/cases/0.38/lifetime_yr/exp_mean"), 0.005),
    ("15-16", "sail factor 0.38, exponential x 0.35", 1.22, "yr", D, _p("sail/cases/0.38/lifetime_yr/exp_min"), 0.005),
    ("15-16", "sail factor 0.38, cycle nominal", 1.95, "yr", D, _p("sail/cases/0.38/lifetime_yr/cycle_nominal"), 0.005),
    ("15-16", "sail factor 0.38, NRLMSIS F10.7 70", 2.52, "yr", D, _p("sail/cases/0.38/lifetime_yr/msis_F70"), 0.005),
    ("15-16", "sail factor 0.5, exponential x 0.35", 0.94, "yr", D, _p("sail/cases/0.5/lifetime_yr/exp_min"), 0.005),
    ("15-16", "sail factor 1.0, NRLMSIS F10.7 70", 1.01, "yr", D, _p("sail/cases/1.0/lifetime_yr/msis_F70"), 0.005),
    ("15-17", "sail area for 5 yr, cycle weak", 0.50, "m2", D, _p("sail/area_for_target_m2/cycle_weak"), 0.005),
    ("15-17", "sail area for 5 yr, NRLMSIS F10.7 70", 0.70, "m2", D, _p("sail/area_for_target_m2/msis_F70"), 0.005),
    ("15-17", "sail area for 5 yr, exponential x 0.35", 0.26, "m2", D, _p("sail/area_for_target_m2/exp_min"), 0.005),
]

INDEPENDENT = [
    ("Rocket equation", "propellant for dv inverts dv for propellant; burn time = m_p/mdot equals the time integral of F/m; linear form error against the series expansion", "rel. 1e-12", "test_dvbud_rocket_manoeuvres.py::test_rocket_inverse_and_burn_time"),
    ("Hohmann, apsis change", "perigee_lowering equals the first Hohmann burn; perigee_after inverts it; Hohmann total for 1 km equals 2 x v da/(4a) to 1e-4", "rel. 1e-12 / 1e-4", "test_dvbud_rocket_manoeuvres.py::test_apsis_and_hohmann_routes"),
    ("Disposal burn", "Cowell two-body integration of the post-burn orbit gives the target perigee", "1 m", "test_dvbud_rocket_manoeuvres.py::test_disposal_burn_numerical_perigee"),
    ("Drag make-up", "rho v^2/(2B) x year equals the TOOL_MAP form pi (C_D A/m) rho a v N_rev; Cowell two-body + drag over 10 orbits gives the same decay (H3a)", "rel. 1e-12 / 0.2 %", "test_dvbud_rocket_manoeuvres.py::test_drag_makeup_two_routes"),
    ("CAM sizing", "Cowell integration of burned and unburned orbits: separation after one orbit (H6a)", "0.1 %", "test_dvbud_rocket_manoeuvres.py::test_cam_alongtrack_numerical"),
    ("Finite-burn loss", "Cowell integration with thrust and mass flow (inertial and tracking laws, perigee lowering) against the sinc closed forms", "rel. 2 % of the loss", "test_dvbud_blowdown_finite.py::test_finite_burn_closed_forms_against_cowell"),
    ("Blow-down", "quadrature against a fine explicit time-stepping of dm/dt = -F/(Isp g0), dv/dt = F/m; isothermal end pressure against Boyle; n = 1 with constant Isp equals the rocket equation", "rel. 1e-5", "test_dvbud_blowdown_finite.py::test_blowdown_quadrature_against_time_stepping"),
    ("Blow-down, book routine", "books/S5 ch09_common.blowdown_state and spend (imported read-only) against the tool", "rel. 1e-3", "test_dvbud_eosat1_book.py::test_book_blowdown_routines_agree"),
    ("Circular decay", "constant scale height: integral against the closed form B H (1/rho_f - 1/rho_0)/sqrt(mu a) with a fixed a", "rel. 1e-6", "test_dvbud_lifetime.py::test_circular_decay_against_closed_form"),
    ("Eccentric decay", "circular limit of the orbit-averaged Gauss equations equals the circular integrator", "rel. 1e-5", "test_dvbud_lifetime.py::test_eccentric_circular_limit"),
    ("Book lifetime routines", "books/S5 ch05_lifetime.life_circular and the ch15 eccentric routine (imported read-only); the latter converges to the tool when its step is cut", "rel. 0.1 % / convergent", "test_dvbud_eosat1_book.py::test_book_lifetime_routines_converge_to_tool"),
    ("SpaceCDF density", "vectorised NRLMSIS 2.1 table equals spacecdf_common density_kg_m3 at 25 points", "rel. 1e-12", "test_dvbud_lifetime.py::test_spacecdf_density_reproduced"),
    ("SpaceCDF Phase A limiting case", "SpaceCDF delta_v_hohmann, delta_v_deorbit, delta_v_plane_change, tsiolkovsky, delta_v_station_keeping and decay_lifetime_years against the tool at SpaceCDF's own inputs (TOOL_MAP section 0)", "rel. 1e-9 / 0.5 %", "test_dvbud_eosat1_book.py::test_spacecdf_phase_a_limiting_case"),
]

DISAGREEMENTS = [
    "**Book Ch 15 eccentric lifetimes are 0.1-0.3 % high (second decimal).** `analysis/ch15_disposal.py` `life_ecc` integrates the orbit-averaged equations by explicit Euler with steps of at most 2 days or 400 m of a. Cutting the step to 100 m / 0.5 day moves its 513 km value from 14.156 to 14.148 yr and its 513 x 390 km value from 4.176 to 4.171 yr, towards the tool's converged 14.145 and 4.169 yr (adaptive RK45, rtol 1e-8). So NUMBERS 15-3 to 15-7 print 4.96, 14.16, 4.18, 1.68, 8.62, 15.04, 6.59 yr where the converged values are 4.95, 14.15, 4.17, 1.67, 8.61, 15.03, 6.58 yr. Chapter 5 (`ch05_lifetime.py`, midpoint steps) already prints the converged 4.95 / 14.15 / 4.17 for the same quantities, so the book disagrees with itself in the second decimal. The tool is right; no conclusion changes. The perigees for 5 years (15-8) move by 0.1-0.2 km for the same reason.",
    "**SpaceCDF `delta_v_station_keeping` density is about 100 times low at 500 km.** Its built-in exponential table gives 6.57e-15 kg/m3 at 500 km (CIRA-72 mean 6.97e-13, NRLMSIS 2.1 F10.7 140 about 6.5e-13). The drag formula itself agrees with the tool (test), but its densities make Phase A drag make-up far too small above 400 km. Reported for SpaceCDF; the tool does not use that table.",
    "**SpaceCDF orbit helpers and the Earth radius.** Until December 2026 they used the mean radius (6371 km) for altitudes where EOSAT-1, prop.yaml and S5 use WGS-84 6378.137 km, which moved the disposal dv at 513 km from 34.32 to 34.37 m/s. SpaceCDF now uses 6378.137 km throughout and gives 34.32 m/s (test).",
    "**CanX-7 mass.** SpaceCDF's `disposal.py` docstring records CanX-7 as 3.75 kg and 4.97 yr; NASA SST-SOA (read 2026-12-04) gives 3.6 kg and a May 2017 to April 2022 descent (4.9 yr), the values S5 uses. The calibration factor 0.38 is SpaceCDF's; with 3.6 kg the tool gives 4.72 yr at 688 km (-4 %).",
]

UNVERIFIED = [
    "Vallado, *Fundamentals of Astrodynamics and Applications* (2013), Table 8-4: the exponential CIRA-72 density table (`data/exponential_cira72.yaml`, status C). The values are those of books/S5 `ch05_lifetime.py` and reproduce prop.yaml's 5.0 / 14.2 yr and brief 03's 450 km figures, but the book is not open and the table was not read in this pass.",
    "The 5 % / 10 % margin roll-up is the EOSAT-1 project's choice (prop.yaml); the ESA EOP guideline read on 2026-12-04 (*Guidelines for the computation of Delta-V and propellant budget*, EOP-PhiMP/2019-07-2155, https://eopro.esa.int/wp-content/uploads/2020/10/Guidelines-for-DeltaV-and-propellant-budget-computation.pdf) applies no blanket dv margin, so the roll-up is configurable and no standard is cited for it.",
    "Orekit and GMAT cross-check routes (TOOL_MAP T9 'External tools') are not built; the independent routes above are Cowell integrations in SciPy.",
]


def _versions() -> str:
    import numpy
    import scipy
    return f"Python {platform.python_version()}, numpy {numpy.__version__}, scipy {scipy.__version__}"


def _count_tests() -> int:
    n = 0
    for p in TESTS.glob("test_*.py"):
        n += len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M))
    return n


def eosat1_table() -> tuple[str, bool]:
    lines = ["| S5 number | Quantity | Volume | Tool | Tolerance | Unit | Case | Result |",
             "|---|---|---|---|---|---|---|---|"]
    ok = True
    for num, q, v, unit, case, get, tol in EOSAT1_ROWS:
        got = get(_case(case).data)
        passed = abs(got - v) <= tol * (1 + 1e-9)
        ok &= passed
        lines.append(f"| {num} | {q} | {v:g} | {got:.6g} | ±{tol:g} | {unit} | `{case}` | "
                     f"{'pass' if passed else 'FAIL'} |")
    return "\n".join(lines) + "\n", ok


def document(bench_dir: str | Path) -> tuple[str, bool]:
    results = bench.run(bench.load_dir(bench_dir))
    ok_b = all(r.passed for r in results)
    eos, ok_e = eosat1_table()
    head = [
        "# c2o_dvbud validation", "",
        f"Generated by `c2o-dvbud validate --report md --write VALIDATION.md` (c2o_dvbud {__version__}) "
        f"on {date.today().isoformat()} with {_versions()}. Do not edit by hand.",
        f"`pytest tools/dvbud/tests` runs {_count_tests()} test functions (more with parametrisation), "
        "including every benchmark below and every row of section 3.", "",
        "Status column: **V** = open source read and the value confirmed on the date shown; "
        "**closed form** = no external source needed, checked by numerical integration in the tests; "
        "**consistency** = agreement with a number the EOSAT-1 configuration or books/S5 already publishes.", "",
        "Method status (TOOL_MAP principle 6): rocket equation, Hohmann/apsis change, plane changes, drag "
        "make-up, finite-burn closed forms and the decay integrators have passing open benchmarks. The blow-down "
        "Isp(P)/F(P) model and the Clohessy-Wiltshire collision-avoidance sizing have only consistency and "
        "numerical checks, so their outputs are labelled **engineering estimate**.", "",
        "## 1. Benchmark files (`benchmarks/*.yaml`)", "",
        bench.report(results, "md"),
        "## 2. Independent-route checks (tests)", "",
        "| Quantity | Check | Agreement | Test |", "|---|---|---|---|",
    ]
    head += [f"| {a} | {b} | {c} | `{d}` |" for a, b, c, d in INDEPENDENT]
    head += ["", "## 3. EOSAT-1 numbers of books/S5 reproduced by the example cases", "",
             "Each row re-runs a case in `examples/eosat1/` and compares with the value printed in "
             "`books/S5-orbit-determination-control-propulsion/NUMBERS.md`. Tolerances are the printed "
             "rounding, wider (±0.015 yr, ±0.2 km) for the Chapter 15 rows that section 4 explains.", "",
             eos,
             "## 4. Disagreements found", ""]
    head += [f"{i + 1}. {t}" for i, t in enumerate(DISAGREEMENTS)]
    head += ["", "## 5. Sources not verified in this pass, and what is not covered", ""]
    head += [f"* {t}" for t in UNVERIFIED]
    return "\n".join(head) + "\n", ok_b and ok_e
