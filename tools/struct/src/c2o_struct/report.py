"""VALIDATION.md, generated: ``c2o-struct validate --report md --full [--write VALIDATION.md]``.

Section 1 is the benchmark table of ``c2o_core.bench.report``; section 3 runs the EOSAT-1
examples and prints each value beside the number the volume prints. Nothing in this file is
typed by hand except the descriptions of the independent-route tests and the notes.
"""
from __future__ import annotations

from pathlib import Path

from . import __version__, validation
from ._core import bench
from .cases import run_case

PKG_ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = PKG_ROOT / "examples" / "eosat1"

# (volume number, value printed in S1, example file, path into result.data, format)
EOSAT1_ROWS = [
    ("N4.15 / H6.7 rail-end bearing stress at 10 g", "7.20 MPa", "eosat1_loads_rail_end.yaml",
     ("margins", 0, "stress_MPa"), "{:.3f} MPa"),
    ("N4.17 MoS yield / ultimate, ECSS Phase B, 7075-T7351", "35.6 / 36.4", "eosat1_loads_rail_end.yaml",
     (("margins", 0, "mos_yield"), ("margins", 0, "mos_ultimate")), "{:.2f} / {:.2f}"),
    ("N4.18 MoS, ECSS correlated", "43.0 / 43.9", "eosat1_loads_rail_end.yaml",
     (("margins", 1, "mos_yield"), ("margins", 1, "mos_ultimate")), "{:.2f} / {:.2f}"),
    ("N4.19 MoS, ECSS analysis only", "31.2 / 22.4", "eosat1_loads_rail_end.yaml",
     (("margins", 2, "mos_yield"), ("margins", 2, "mos_ultimate")), "{:.2f} / {:.2f}"),
    ("N4.21 MoS, GEVS protoflight", "47.4 / 49.1", "eosat1_loads_rail_end.yaml",
     (("margins", 3, "mos_yield"), ("margins", 3, "mos_ultimate")), "{:.2f} / {:.2f}"),
    ("H6.7 MoS yield, 7075-T6 typical", "41 (41.4 in N4.17)", "eosat1_loads_rail_end.yaml",
     ("margins", 5, "mos_yield"), "{:.2f}"),
    ("N5.4 box X: EI, GA", "19 268 N m2; 2.04e6 N", "eosat1_beam_frame.yaml",
     (("box", "x", "EI"), ("box", "x", "GA")), "{:.0f} N m2; {:.3g} N"),
    ("N5.7 rail stress, web shear, MoS y rail / u rail / y web", "16.7 MPa; 13.7 MPa; 14.8 / 15.2 / 10.1",
     "eosat1_beam_frame.yaml", (("bending", "x", "sigma_rail_MPa"), ("bending", "x", "tau_web_MPa"),
                                ("bending", "x", "mos_yield_rail"), ("bending", "x", "mos_ultimate_rail"),
                                ("bending", "x", "mos_yield_web")), "{:.2f} MPa; {:.2f} MPa; {:.1f} / {:.1f} / {:.1f}"),
    ("N5.11 braced rail: slenderness, P_cr, MoS", "73.5; 3951 N; +5.93", "eosat1_beam_frame.yaml",
     (("columns", "braced at the deck ribs", "slenderness"), ("columns", "braced at the deck ribs", "P_cr"),
      ("columns", "braced at the deck ribs", "mos_buckling")), "{:.1f}; {:.0f} N; {:+.2f}"),
    ("N5.12 unbraced rail: P_cr, MoS", "439 N; -0.23", "eosat1_beam_frame.yaml",
     (("columns", "unbraced", "P_cr"), ("columns", "unbraced", "mos_buckling")), "{:.0f} N; {:+.2f}"),
    ("N5.16-N5.18 box X fixed: bending, shear, combined", "633.9; 335.4; 296.5 Hz", "eosat1_beam_frame.yaml",
     (("frequencies", "x", "fixed", "bending"), ("frequencies", "x", "shear"),
      ("frequencies", "x", "fixed", "combined")), "{:.1f}; {:.1f}; {:.1f} Hz"),
    ("N5.20 box X, E-10 layout, fixed: FE, Rayleigh", "290.5; 291.5 Hz", "eosat1_modal_box_layout.yaml",
     (("modes", 0, "f_hz"), ("rayleigh_hz",)), "{:.1f}; {:.1f} Hz"),
    ("H4.4-H4.5 wing panel D, SSSS f1, FD Richardson", "6.94 N m; 47.57 Hz; 47.572 Hz", "eosat1_plate_panels.yaml",
     (("panels", "stowed wing panel (SSSS idealisation)", "D_Nm"),
      ("panels", "stowed wing panel (SSSS idealisation)", "f1_hz"),
      ("panels", "stowed wing panel (SSSS idealisation)", "fd", "richardson")), "{:.3f} N m; {:.2f} Hz; {:.3f} Hz"),
    ("N6.60 P6.1 SSSS; CCCC Richardson", "175.3; 332.0 Hz", "eosat1_plate_panels.yaml",
     (("panels", "P6.1 6061 plate 200 x 300 x 2 mm, SSSS", "f1_hz"),
      ("panels", "P6.1 6061 plate 200 x 300 x 2 mm, CCCC", "f1_hz")), "{:.1f}; {:.1f} Hz"),
    ("N6.23 / N6.40 sandwich D", "325.8; 1397 N m", "eosat1_plate_panels.yaml",
     (("panels", "honeycomb substrate 0.3/5/0.3 (wing areal density held)", "D_Nm"),
      ("panels", "deck sandwich 0.5/8/0.5, bare deck without the imager (N6.40)", "D_Nm")), "{:.1f}; {:.1f} N m"),
    ("N7.6 P_min sep, P_min slip, P_max (with thermal)", "1104; 1436.5; 2831 N", "eosat1_joint_imager_m3.yaml",
     (("P_min_sep_N",), ("P_min_slip_N",), ("P_max_N",)), "{:.1f}; {:.1f}; {:.1f} N"),
    ("N7.7 k_b; k_c; phi", "146.6; 540.9 kN/mm; 0.213", "eosat1_joint_imager_m3.yaml",
     (("k_bolt_N_per_m",), ("k_member_N_per_m",), ("phi",)), "{:.4g}; {:.4g} N/m; {:.3f}"),
    ("N7.11 axial: MoS sep / tension ult / yield", "+4.62 / +0.94 / +0.55", "eosat1_joint_imager_m3.yaml",
     (("cases", "axial", "mos_separation"), ("cases", "axial", "mos_tension_ultimate"),
      ("cases", "axial", "mos_yield")), "{:+.2f} / {:+.2f} / {:+.2f}"),
    ("N7.12 lateral: MoS sep / slip / tension ult / yield / interaction", "+1.24 / -0.57 / +0.91 / +0.53 / +0.89",
     "eosat1_joint_imager_m3.yaml",
     (("cases", "lateral", "mos_separation"), ("cases", "lateral", "mos_slip"),
      ("cases", "lateral", "mos_tension_ultimate"), ("cases", "lateral", "mos_yield"),
      ("cases", "lateral", "mos_interaction")), "{:+.3f} / {:+.2f} / {:+.2f} / {:+.2f} / {:+.2f}"),
    ("N7.5 thermal preload change at -20 / +60 C", "-131.0 / +131.0 N", "eosat1_joint_imager_m3.yaml",
     (("thermal", "dP_N", 0), ("thermal", "dP_N", 1)), "{:+.1f} / {:+.1f} N"),
    ("N8.6-N8.10 X model modes 1-5", "122.5, 128.0, 268.8, 327.3, 567.4 Hz", "eosat1_modal_x.yaml",
     tuple(("modes", i, "f_hz") for i in range(5)), "{:.1f}, {:.1f}, {:.1f}, {:.1f}, {:.1f} Hz"),
    ("N8.6 mode 1 effective mass", "3.157 kg", "eosat1_modal_x.yaml", ("modes", 0, "meff_kg"), "{:.3f} kg"),
    ("N8.21 Dunkerley; Rayleigh", "79.7; 140.1 Hz", "eosat1_modal_x.yaml",
     (("dunkerley_hz",), ("rayleigh_hz",)), "{:.1f}; {:.1f} Hz"),
    ("H3.5 protoflight envelope", "8.19 g rms", "eosat1_random_imager.yaml", ("input_grms",), "{:.4f} g rms"),
    ("H5.2-H5.4 imager: Miles, direct, 3-sigma, force", "13.73; 13.74 g rms; 41.2 g; 444 N", "eosat1_random_imager.yaml",
     (("responses", "imager (E-13)", "miles_grms"), ("responses", "imager (E-13)", "direct_grms"),
      ("responses", "imager (E-13)", "peak_g"), ("responses", "imager (E-13)", "force_N")),
     "{:.3f}; {:.3f} g rms; {:.2f} g; {:.1f} N"),
    ("R9.9 bracket allocation 384.7 Hz: Miles / direct, force", "15.54 / 15.56 g rms, 503 N", "eosat1_random_imager.yaml",
     (("responses", "imager at the Ch. 8 bracket allocation", "miles_grms"),
      ("responses", "imager at the Ch. 8 bracket allocation", "direct_grms"),
      ("responses", "imager at the Ch. 8 bracket allocation", "force_N")), "{:.3f} / {:.3f} g rms, {:.0f} N"),
    ("N8.1 peak transmissibility Q 5 / 10 / 25", "5.12 / 10.06 / 25.02", "eosat1_sine.yaml",
     (("modes", "Q 5 mode", "H_peak"), ("modes", "imager signature survey", "H_peak"),
      ("modes", "spacecraft mode Q 25", "H_peak")), "{:.3f} / {:.3f} / {:.3f}"),
    ("R9.40 Q 25 at 80 Hz, 4 oct/min: t_hp, cycles, eta", "0.87 s, 69, 0.361", "eosat1_sine.yaml",
     (("modes", "P9.5 Q 25 mode", "t_halfpower_s"), ("modes", "P9.5 Q 25 mode", "cycles_halfpower"),
      ("modes", "P9.5 Q 25 mode", "eta")), "{:.3f} s, {:.1f}, {:.4f}"),
    ("R9.41 imager response to 1.5 g at 100 Hz", "1.69 g", "eosat1_sine.yaml",
     ("modes", "imager under 100 Hz sine", "response_at_g"), "{:.3f} g"),
    ("13.16-13.17 burst: transmissibility at 25 Hz, highest frequency for 5 %", "1.043; 26.7 Hz", "eosat1_sine.yaml",
     (("bursts", "lateral burst", "H_at_burst"), ("bursts", "lateral burst", "f_max_hz")), "{:.4f}; {:.2f} Hz"),
]

INDEPENDENT = [
    ("Factor products", "chain multipliers equal the hand products of ECSS Tables 4-1 to 4-3", "test_struct_loads.py::test_ecss_chain_matches_hand_products"),
    ("Rail-end MoS", "MoS from the hand stress 12.40 x 10 g0 / 4 / 6.5^2 mm2; S1 ch04 output", "test_struct_loads.py::test_eosat1_rail_end_reproduces_s1"),
    ("Principal second moments", "closed form vs numerical eigenvalues of the section tensor", "test_struct_beam.py::test_equal_angle_against_hand_and_mohr"),
    ("Beam deflection", "closed form vs static solve of the stick-model stiffness", "test_struct_beam.py::test_bending_closed_forms_against_beam_fe"),
    ("Johnson-Euler", "both curves equal sy/2 at the transition slenderness", "test_struct_beam.py::test_columns"),
    ("Beam frequencies", "closed forms (fixed, pinned, cantilever) vs Euler-Bernoulli FE; shear beam vs Timoshenko FE with EI x 1e6", "test_struct_beam.py"),
    ("Plate SSSS", "Navier closed form vs FD 20/40/80 + Richardson (modes 1 and 2)", "test_struct_plate.py::test_ssss_closed_form_against_fd"),
    ("Sandwich rigidity", "thin-face form vs exact two-face sum as t_f -> 0", "test_struct_plate.py::test_rigidity_and_sandwich"),
    ("Cone stiffness", "closed form vs numerical integral of the frustum compliance", "test_struct_joint.py::test_preload_and_stiffness_s1"),
    ("Thermal preload", "series-stiffness formula vs compatibility of bolt and members", "test_struct_joint.py::test_thermal_change_two_routes"),
    ("Preload bounds", "all seven printed rows of NASA TM-106943 Table I", "test_struct_joint.py::test_chambers_table_i"),
    ("Two-mass eigenvalues", "stick model vs 2 x 2 flexibility eigenproblem in closed form", "test_struct_modal.py::test_two_dof_closed_form"),
    ("Rayleigh ratio", "cantilever Rayleigh / eigen = sqrt(162/13) / 1.8751^2", "test_struct_modal.py::test_ccx_cantilever_and_bounds"),
    ("Effective masses", "sum = free mass; free + support = 12.40 kg", "test_struct_modal.py::test_effective_mass_sum_and_support_mass"),
    ("PSD integral", "closed-form log-log segments vs trapezoid on 400 001 points", "test_struct_random.py::test_segment_integral_against_trapezoid"),
    ("Miles", "white-noise limit of the direct integral, Miles x sqrt(1 + 1/Q^2)", "test_struct_random.py::test_miles_is_the_white_noise_limit"),
    ("Random, second code", "tools/testlevels PSD, miles and sdof_grms (separate implementation) give the same values", "test_struct_random.py::test_against_testlevels_implementation"),
    ("Peak transmissibility", "closed form vs argmax on 2 000 001 points", "test_struct_sine.py::test_peak_closed_form_against_numerical_argmax"),
    ("Notches", "notched input times |H| equals the limit (response and interface force)", "test_struct_sine.py::test_notches_hold_the_limit"),
    ("Book prototypes", "books/S1 analysis/ch05_common.py angle_props, box_props, envelope, miles (imported read-only) equal the tool", "test_struct_cases_cli.py::test_matches_book_prototypes"),
    ("SpaceCDF Phase A", "SpaceCDF launch_loads('falcon_9') through the tool with unit factors (TOOL_MAP §0)", "test_struct_loads.py::test_spacecdf_phase_a_limiting_case"),
]

NOTES = """## 5. Disagreements and notes

* No EOSAT-1 number of S1 differs from the tool beyond the rounding of the printed value. Two
  printed values are rounded the wrong way (below); the S1 scripts are right in both cases.
* N5.6 prints the fixed-end moment as 63.1 N m; W L / 12 = 2067.24 x 0.366 / 12 = 63.05 N m,
  which rounds to 63.0 (or 63.05). The S1 script value is right.
* N7.12 prints the lateral separation MoS as +1.24; the S1 script itself gives 1.2347
  (`out/ch07_joints.json`), which rounds to +1.23. A rounding slip in the book.
* N8.6 prints m_eff 3.157 kg; the example gives 3.158 kg because it enters the local frequencies
  as printed (127.97 Hz, 462.5 Hz) where the S1 script carries 127.966 Hz and 462.52 Hz. With
  the unrounded inputs the two agree to 1e-4.
* The beam frame and joint examples exit 1 on purpose: the unbraced rail buckles (N5.12, MoS
  -0.23) and the imager joint slips at mu = 0.10 (N7.12, MoS -0.57), as S1 teaches before it
  adds deck ribs and dowel pins.
* S1 Ch. 7 takes the joint gapping and sliding factor as KQ KP KM FOSY KLD = 1.98 and marks
  the ECSS Table 4-4 cell "to confirm". The 2026-12-04 reading of Table 4-4 could not separate
  its gapping columns reliably; the tool uses the same 1.98 (``factors: {kld: typical}``) and
  the point stays open for the editor.
* SpaceCDF's ``launch_loads('falcon_9')`` gives (6.0, 2.0) g, a primary-payload envelope; S1
  E-02 uses the dispenser values (10, 17) g. Already noted in S1 TOOLS.md; recorded by a test.
"""

CONFIRM = """## 6. To confirm

* Leissa, NASA SP-160: the clamped square plate value 35.99 (benchmark status C). The NTRS
  PDF could not be fetched on 2026-12-04; read the table and add its number to the benchmark.
* CalculiX example density: the manual page does not print it; 7.8e-9 t/mm3 is assumed and
  reproduces the published 13 096 Hz to 0.01 %.
* Sine has no published open benchmark yet (closed form and S1 consistency only), so its
  outputs carry the label "engineering estimate".
"""


def _pick(data, path):
    for k in path:
        data = data[k]
    return float(data)


def eosat1_table() -> str:
    cache: dict = {}
    lines = ["| S1 number | Value in S1 | Tool | Example |", "|---|---|---|---|"]
    for label, book, ex, paths, fmt in EOSAT1_ROWS:
        if ex not in cache:
            cache[ex] = run_case(EXAMPLES / ex).data
        if paths and isinstance(paths[0], str):
            paths = (paths,)
        vals = [_pick(cache[ex], p) for p in paths]
        lines.append(f"| {label} | {book} | {fmt.format(*vals)} | `{ex}` |")
    return "\n".join(lines) + "\n"


def document(bench_dir: str | Path | None = None) -> str:
    d = Path(bench_dir) if bench_dir else validation.BENCH_DIR
    results = bench.run(bench.load_dir(d))
    status = validation.table()
    out = [
        "# c2o_struct validation cases",
        "",
        f"Generated by `c2o-struct validate --report md --full` (c2o_struct {__version__}). Status column:",
        "**V** = published open source, read and confirmed on the date given; **C** = published, to",
        "re-read before a volume cites it; **closed form** = no external source needed;",
        "**consistency** = agreement with a number volume S1 publishes in its `NUMBERS.md`.",
        "",
        "## 1. Benchmark files (`benchmarks/*.yaml`)",
        "",
        bench.report(results, "md").rstrip(),
        "",
        "## 2. Method status",
        "",
        "A method is *validated* when a benchmark of status V passes. Without one, its outputs",
        "are labelled *engineering estimate* and may not close a verification item (principle 6).",
        "",
        "| Method | Status | Benchmarks |",
        "|---|---|---|",
    ]
    for fam, st in status.items():
        ids = ", ".join(f"{r.case.id} ({r.case.status})" for r in results if validation.family(r.case.method) == fam)
        out.append(f"| {fam} | {st} | {ids} |")
    out += ["", "## 3. EOSAT-1 numbers of S1 reproduced through the tool's API", "",
            "Each value below is recomputed now from the example case files (`examples/eosat1/`).", "",
            eosat1_table().rstrip(), "",
            "## 4. Independent-route checks (tests)", "",
            "| Quantity | Second route | Test |", "|---|---|---|"]
    out += [f"| {a} | {b} | `{c}` |" for a, b, c in INDEPENDENT]
    out += ["", NOTES.rstrip(), "", CONFIRM.rstrip(), ""]
    return "\n".join(out)
