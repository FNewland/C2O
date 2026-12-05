"""VALIDATION.md writer: ``c2o-adcsbud validate --report md --write VALIDATION.md``.

Section 1 runs the benchmark files, section 3 re-runs the EOSAT-1 example cases and
compares them with the numbers books/S4 publishes. Sections 2, 4 and 5 list the
independent-route tests, the disagreements found and the sources not verified.
"""
from __future__ import annotations

import platform
from datetime import date
from pathlib import Path

from . import __version__
from ._core import bench

EX = Path(__file__).resolve().parents[2] / "examples" / "eosat1"

#: (volume number, value in the volume, unit, case file, path in result, scale to the unit, tolerance)
EOSAT1_ROWS = [
    ("H3 gravity gradient (worst case)", 2.198e-7, "N m", "eosat1_disturbances.yaml", "gravity_gradient", 1, 5e-11),
    ("H3 aerodynamic", 2.291e-7, "N m", "eosat1_disturbances.yaml", "aerodynamic", 1, 5e-11),
    ("H3 solar radiation pressure", 1.158e-7, "N m", "eosat1_disturbances.yaml", "solar_pressure", 1, 5e-11),
    ("H3 residual dipole (polar field)", 5.532e-7, "N m", "eosat1_disturbances.yaml", "magnetic", 1, 5e-11),
    ("H3 sum of magnitudes", 1.118e-6, "N m", "eosat1_disturbances.yaml", "total", 1, 5e-10),
    ("H3 RSS", 6.482e-7, "N m", "eosat1_disturbances.yaml", "rss", 1, 5e-11),
    ("B2 config-comment formula 3 mu/r^3 dI", 4.396e-7, "N m", "eosat1_disturbances.yaml", "gg_comment_formula_Nm", 1, 5e-11),
    ("H4 secular bound RSS x period", 3.67, "mN m s/orbit", "eosat1_disturbances.yaml", "momentum_per_orbit/bound_rss_x_period_Nms", 1e3, 0.005),
    ("H4 aerodynamic per orbit", 1.30, "mN m s/orbit", "eosat1_disturbances.yaml", "momentum_per_orbit/aero_secular_per_orbit_Nms", 1e3, 0.005),
    ("H4 dipole cyclic amplitude T/2n", 0.25, "mN m s", "eosat1_disturbances.yaml", "momentum_per_orbit/magnetic_cyclic_amplitude_Nms", 1e3, 0.005),
    ("WE4.4 aero torque, F10.7 70", 8.732e-9, "N m", "eosat1_disturbances.yaml", "density_cases/0/aero_torque_Nm", 1, 5e-12),
    ("WE4.4 aero torque, F10.7 140", 5.370e-8, "N m", "eosat1_disturbances.yaml", "density_cases/1/aero_torque_Nm", 1, 5e-11),
    ("WE4.4 aero torque, F10.7 200", 1.276e-7, "N m", "eosat1_disturbances.yaml", "density_cases/2/aero_torque_Nm", 1, 5e-11),
    ("WE4.3 model S total |h|, 1 orbit", 0.5827, "mN m s", "eosat1_momentum_sim.yaml", "per_source/total/h_1orbit_Nms", 1e3, 2e-4),
    ("WE4.3 model S total |h|, 3 orbits", 1.7529, "mN m s", "eosat1_momentum_sim.yaml", "per_source/total/h_end_Nms", 1e3, 2e-4),
    ("WE4.3 model S SRP |h|, 3 orbits", 1.0787, "mN m s", "eosat1_momentum_sim.yaml", "per_source/srp/h_end_Nms", 1e3, 2e-4),
    ("WE4.3 model S dipole peak |h|", 1.2107, "mN m s", "eosat1_momentum_sim.yaml", "per_source/mag/h_peak_Nms", 1e3, 2e-4),
    ("WE4.3 model S orbits to 70 % of Z", 72, "orbits", "eosat1_momentum_sim.yaml", "orbits_to_threshold", 1, 0.5),
    ("WE4.3 model W total |h|, 1 orbit", 1.3899, "mN m s", "eosat1_momentum_worst.yaml", "per_source/total/h_1orbit_Nms", 1e3, 2e-4),
    ("WE4.3 model W total |h|, 3 orbits", 3.8860, "mN m s", "eosat1_momentum_worst.yaml", "per_source/total/h_end_Nms", 1e3, 2e-4),
    ("WE4.3 model W aero |h|, 3 orbits", 3.9014, "mN m s", "eosat1_momentum_worst.yaml", "per_source/aero/h_end_Nms", 1e3, 2e-4),
    ("WE4.3 model W dipole (IGRF-14) |h|, 3 orbits", 0.7122, "mN m s", "eosat1_momentum_worst.yaml", "per_source/mag/h_end_Nms", 1e3, 2e-4),
    ("H4/WE6.1 envelope X", 73.4, "mN m s", "eosat1_actuators.yaml", "wheels/envelope_xyz_Nms/0", 1e3, 0.05),
    ("H4/WE6.1 envelope Z", 59.9, "mN m s", "eosat1_actuators.yaml", "wheels/envelope_xyz_Nms/2", 1e3, 0.05),
    ("WE6.1 torque envelope X", 4.90, "mN m", "eosat1_actuators.yaml", "wheels/torque_xyz_Nm/0", 1e3, 0.005),
    ("WE6.1 worst direction (inscribed)", 46.4, "mN m s", "eosat1_actuators.yaml", "wheels/inscribed_Nms", 1e3, 0.05),
    ("WE6.1 trigger with bias, X", 35.3, "mN m s", "eosat1_actuators.yaml", "wheels/trigger_xyz_Nms/0", 1e3, 0.05),
    ("WE6.1 trigger with bias, Z", 28.9, "mN m s", "eosat1_actuators.yaml", "wheels/trigger_xyz_Nms/2", 1e3, 0.05),
    ("WE6.1 trigger with bias, worst", 18.9, "mN m s", "eosat1_actuators.yaml", "wheels/trigger_worst_Nms", 1e3, 0.05),
    ("WE6.1 orbits to trigger, worst, 3.67/orbit", 5.1, "orbits", "eosat1_actuators.yaml", "desaturation_interval/0/orbits", 1, 0.05),
    ("WE6.1 orbits to trigger, Z, 3.67/orbit", 7.9, "orbits", "eosat1_actuators.yaml", "desaturation_interval/1/orbits", 1, 0.05),
    ("WE6.1 orbits to trigger, aero only", 14.5, "orbits", "eosat1_actuators.yaml", "desaturation_interval/2/orbits", 1, 0.05),
    ("Table 6.2 3-of-4 condition number", 2.175, "-", "eosat1_actuators.yaml", "wheels/subsets/0/condition", 1, 5e-4),
    ("Table 6.2 3-of-4 worst direction", 23.2, "mN m s", "eosat1_actuators.yaml", "wheels/subsets/0/inscribed_Nms", 1e3, 0.05),
    ("H5 dump time lower bound, 20 mN m s at 30 uT", 417, "s", "eosat1_actuators.yaml", "magnetorquers/dump_time_lower_bound_s", 1, 0.5),
    ("H5 desaturation gain k/2n", 0.91, "-", "eosat1_actuators.yaml", "magnetorquers/desat_gain_over_2n", 1, 0.005),
    ("H5 MTQ torque, equator field", 3.96e-5, "N m", "eosat1_actuators.yaml", "magnetorquers/torque_range_Nm/0", 1, 5e-8),
    ("WE6.3 slew momentum", 1.31, "mN m s", "eosat1_actuators.yaml", "slews/0/peak_momentum_Nms", 1e3, 0.005),
    ("WE6.3 acceleration time", 0.27, "s", "eosat1_actuators.yaml", "slews/0/accel_time_s", 1, 0.005),
    ("Ch. 4 thrust torque BOL", 1.650, "mN m", "s4_former_monoprop_actuators.yaml", "thrust/torque_Nm", 1e3, 5e-4),
    ("Ch. 4 angular impulse per burn", 350, "mN m s", "s4_former_monoprop_actuators.yaml", "thrust/angular_impulse_Nms", 1e3, 0.5),
    ("Ch. 4 ratio to Y envelope", 4.78, "-", "s4_former_monoprop_actuators.yaml", "thrust/ratio_to_envelope", 1, 0.005),
    ("Ch. 4 time to saturate at BOL", 44.5, "s", "s4_former_monoprop_actuators.yaml", "thrust/saturation_time_s", 1, 0.05),
    ("Ch. 4 max offset for one burn (70 % Y)", 0.73, "mm", "s4_former_monoprop_actuators.yaml", "thrust/max_offset_m", 1e3, 0.005),
    ("Ch. 11 AKE 1 sigma per axis", 22.60, "arcsec", "eosat1_pointing.yaml", "FINE cross-boresight/AKE/sigma", 1, 0.005),
    ("Ch. 11 AKE 3 sigma per axis", 0.0188, "deg", "eosat1_pointing.yaml", "FINE cross-boresight/AKE/total", 1 / 3600, 5e-5),
    ("Ch. 11 AKE radial 3 sigma", 0.0266, "deg", "eosat1_pointing.yaml", "FINE cross-boresight/AKE/radial", 1 / 3600, 5e-5),
    ("Ch. 11 APE 1 sigma per axis", 28.8, "arcsec", "eosat1_pointing.yaml", "FINE cross-boresight/APE/sigma", 1, 0.05),
    ("Ch. 11 APE 3 sigma per axis", 0.0240, "deg", "eosat1_pointing.yaml", "FINE cross-boresight/APE/total", 1 / 3600, 5e-5),
    ("Ch. 11 APE radial 3 sigma", 0.0339, "deg", "eosat1_pointing.yaml", "FINE cross-boresight/APE/radial", 1 / 3600, 5e-5),
    ("Ch. 11 deadband drift in 8.4 s, RSS torque", 31.4, "arcsec", "eosat1_pointing.yaml", "stability/deadband RSS torque/drift_in_window", 1, 0.05),
    ("Ch. 11 deadband exit time, RSS torque", 6.4, "s", "eosat1_pointing.yaml", "stability/deadband RSS torque/exit_time_s", 1, 0.05),
    ("Ch. 11 dynamic imbalance for 2 arcsec", 1454, "g mm2", "eosat1_pointing.yaml", "stability/imbalance 2 arcsec allocation/dynamic_kgm2", 1e9, 0.5),
    ("Ch. 11 static imbalance for 2 arcsec", 29, "g mm", "eosat1_pointing.yaml", "stability/imbalance 2 arcsec allocation/static_kgm", 1e6, 0.5),
    ("Ch. 11 motion at the rate gate in 8.4 s", 151, "arcsec", "eosat1_pointing.yaml", "stability/rate_gate_motion", 1, 0.5),
]

INDEPENDENT = [
    ("Gravity-gradient worst case", "closed form (3 mu/2r^3) dI vs max of the vector form over 65 341 nadir directions", "rel. 1e-4", "test_torques.py::test_gravity_gradient_closed_form_equals_vector_search"),
    ("Gravity-gradient factor", "vector form at 45 deg equals (3 mu/2r^3) dI, half the TOOL_MAP/aocs.yaml form", "rel. 1e-12", "test_torques.py::test_gravity_gradient_factor_half"),
    ("Four torque models", "SpaceCDF Phase A compute_disturbance_torques at its own inputs (TOOL_MAP section 0 rule)", "rel. 1e-6", "test_torques.py::test_spacecdf_phase_a_limiting_case"),
    ("IGRF-14 synthesis", "B = -grad V by central differences of the potential", "1e-6 relative", "test_env.py::test_igrf_field_is_minus_gradient_of_potential"),
    ("IGRF-14 degree 1", "n = 1 synthesis vs closed-form centred dipole", "rel. 1e-12", "test_env.py::test_igrf_degree1_equals_centred_dipole_formula"),
    ("Field models", "books/S4 ch04_disturbances.py functions (imported read-only)", "rel. 1e-12", "test_env.py::test_book_field_functions_match"),
    ("Momentum integrator, pitch", "constant body torque about the orbit normal: h = T t", "rel. 1e-12", "test_profile.py::test_pitch_torque_accumulates_linearly"),
    ("Momentum integrator, roll", "constant roll torque bounded by 2T/n (roll/yaw exchange)", "rel. 2e-3", "test_profile.py::test_roll_torque_is_bounded_by_2T_over_n"),
    ("Along-orbit aero, model W", "pitch momentum after 3 orbits vs T_aero x t", "rel. 3e-3", "test_profile.py::test_worst_aero_pitch_equals_T_times_t"),
    ("Eclipse along the track", "cylindrical eclipse fraction from c2o_core.orbit.eclipse_fraction", "0.01", "test_profile.py::test_circular_track_and_eclipse_fraction"),
    ("Wheel envelope", "linear programme (HiGHS) vs exact zonotope facets, 300 directions", "rel. 1e-7", "test_wheels.py::test_lp_and_facets_agree_everywhere"),
    ("Wheel envelope, axes", "closed forms 4h cos(el) cos 45 and 4h sin(el)", "rel. 1e-12", "test_wheels.py::test_capacity_and_axis_envelopes"),
    ("Worst direction", "exact facet minimum vs 4000-direction sampling (sampling is an upper bound)", "rel. 2e-3", "test_wheels.py::test_inscribed_exact_vs_sampling"),
    ("Desaturation trigger", "closed form vs bisection on 200 directions; Z closed form 2(0.7h - h_b)", "rel. 1e-9", "test_wheels.py::test_trigger_closed_form_and_bisection"),
    ("Slew", "closed form vs solve_ivp with event detection (bang-bang and rate-limited)", "rel. 1e-8", "test_mtq_slew.py::test_bang_bang_closed_form_and_simulation"),
    ("MTQ sizing", "torque route T/B equals the one-orbit momentum route H/(P B)", "rel. 1e-12", "test_mtq_slew.py::test_mtq_sizing_routes"),
    ("Distribution conversions", "uniform B/sqrt 3 and sinusoid A/sqrt 2 vs Monte Carlo (seed 20261204)", "rel. 5e-3", "test_pointing.py::test_distribution_conversions_against_monte_carlo"),
    ("Summation rule", "mean + 3 sigma vs the 99.73 % quantile of a Monte Carlo sum", "rel. 1e-2", "test_pointing.py::test_summation_against_monte_carlo"),
    ("Radial (Rayleigh) route", "sigma sqrt(-2 ln(1-P)) vs Monte Carlo radial quantile", "rel. 1e-2", "test_pointing.py::test_radial_routes"),
]

DISAGREEMENTS = [
    "**Gravity-gradient factor (TOOL_MAP T8 and aocs.yaml).** `tools/TOOL_MAP.md` T8 writes T_gg = 3mu/R^3 |Iz - Iy| sin 2theta "
    "and the `aocs.yaml` disturbances comment uses 3mu/R^3 dI (4.4e-7 N m at 513 km). The correct worst case is "
    "(3mu/2R^3) dI = 2.198e-7 N m; the vector form and the brute-force search agree with it. books/S4 is right "
    "(finding B2); TOOL_MAP's formula should gain the factor 1/2.",
    "**Sign of the WE4.3 aero check.** books/S4 `ch04_disturbances.py` prints `-h_y` for the model W pitch check; with "
    "the arm along +Z and the flow along +X the torque is about -Y and h_y is positive, so the printed value carries a "
    "minus sign that NUMBERS_ch04 drops. The magnitude (3.9014 mN m s) is reproduced; only the sign convention of the print differs.",
    "**SpaceCDF slew torque (not used by the tool).** `spacecdf_common.physics.aocs.compute_aocs_design` sizes the "
    "slew torque as 4 I (rate in rad/s) / (angle in degrees), which mixes units; the bang-bang relation is "
    "T = 4 theta I / t^2 (theta in rad). Reported for the SpaceCDF owner; the tool does not use that formula.",
    "No disagreement was found with any EOSAT-1 number of books/S4 that the tool reproduces (section 3).",
]

NOT_VERIFIED = [
    "NASA SP-8024, SP-8058, SP-8027 and SP-8018 are cited for the torque models but give no numerical example "
    "that could be checked in this pass; the gravity-gradient method therefore has no published numerical benchmark "
    "and is labelled an engineering estimate.",
    "ESSB-HB-E-003 (ESA Pointing Error Engineering Handbook): the everyspec PDF could not be read by the fetch tool "
    "(binary); its examples were not used.",
    "The MIT OCW 16.851 slide on gravity gradient prints 6.7e-5 N m/deg for I = 1000 kg m2, but its input rate could "
    "not be read reliably from the extracted text, so it was not used as a benchmark.",
    "No open, numerically verified case was found in this pass for the wheel-pyramid envelope, the along-orbit "
    "momentum build-up or the slew time; those methods carry closed-form and consistency checks only and stay "
    "engineering estimates. Basilisk (the TOOL_MAP numerical route) is not installed in this environment.",
]


def _get(d, path: str):
    for k in path.split("/"):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return float(d)


def eosat1_table() -> tuple[str, bool]:
    from .cases import run_case
    cache: dict = {}
    lines = ["| Volume number | Value in the volume | Tool | Unit | Tolerance | Result | Case file |",
             "|---|---|---|---|---|---|---|"]
    ok_all = True
    for name, val, unit, case, path, scale, tol in EOSAT1_ROWS:
        if case not in cache:
            cache[case] = run_case(EX / case).data
        got = _get(cache[case], path) * scale
        ok = abs(got - val) <= tol
        ok_all &= ok
        label = name.replace("|", "\\|")
        lines.append(f"| {label} | {val:g} | {got:.5g} | {unit} | ±{tol:g} | {'pass' if ok else 'FAIL'} | `{case}` |")
    return "\n".join(lines) + "\n", ok_all


def document(bench_dir: str | Path) -> tuple[str, bool]:
    import numpy
    import scipy
    results = bench.run(bench.load_dir(bench_dir))
    tab, ok3 = eosat1_table()
    ok = all(r.passed for r in results) and ok3
    n_v = sum(1 for r in results if r.case.status == "V")
    out = [
        "# c2o_adcsbud validation cases", "",
        f"Generated by `c2o-adcsbud validate --report md --write VALIDATION.md` (c2o_adcsbud {__version__}) on "
        f"{date.today().isoformat()} with Python {platform.python_version()}, numpy {numpy.__version__}, "
        f"scipy {scipy.__version__}. Run `pytest tools/adcsbud/tests` for the independent-route checks of section 2.", "",
        "Status column: **V** = published open source read and its number confirmed on the date shown; "
        "**closed form** = no external source needed; **consistency** = agreement with a number books/S4 publishes "
        "in its `NUMBERS.md`.", "",
        "## 1. Benchmark files (`benchmarks/*.yaml`)", "",
        bench.report(results, "md"),
        f"{n_v} cases rest on published open sources (status V). Methods and their status:", "",
        "| Method | Published benchmark | Output label |", "|---|---|---|",
        "| Aerodynamic torque | MIT OCW 16.851 L9 (V) | benchmarked |",
        "| Solar radiation pressure torque | MIT OCW 16.851 L9 (V) | benchmarked |",
        "| Residual-dipole torque | MIT OCW 16.851 L9 (V) | benchmarked |",
        "| Magnetorquer dipole sizing (D = T/B) | MIT OCW 16.851 L9, same pair inverted (V) | benchmarked |",
        "| Pointing budget, periodic terms in windowed indices | ECSS-E-HB-60-10A Annex C.7.4 (V, two cases) | benchmarked |",
        "| Gravity-gradient torque | none verified (closed form + S4 consistency) | engineering estimate |",
        "| Momentum along the orbit | none verified (S4 consistency, limiting cases) | engineering estimate |",
        "| Wheel envelope and trigger | none verified (closed form + S4 consistency) | engineering estimate |",
        "| Slew time | none verified (closed form) | engineering estimate |",
        "| Stability helpers (deadband drift, imbalance) | none | engineering estimate |", "",
        "## 2. Independent-route checks (tests)", "",
        "| # | Quantity | Check | Agreement | Test |", "|---|---|---|---|---|",
    ]
    out += [f"| {i} | {a} | {b} | {c} | `{d}` |" for i, (a, b, c, d) in enumerate(INDEPENDENT, 1)]
    out += ["", "## 3. EOSAT-1 numbers of books/S4 reproduced through the tool's API", "",
            "Every row re-runs an example case in `examples/eosat1/`; `test_adcsbud_cases_cli.py` asserts the same values.", "",
            tab, "## 4. Disagreements found", ""]
    out += [f"* {x}" for x in DISAGREEMENTS]
    out += ["", "## 5. Sources not verified in this pass", ""]
    out += [f"* {x}" for x in NOT_VERIFIED]
    out.append("")
    return "\n".join(out), ok
