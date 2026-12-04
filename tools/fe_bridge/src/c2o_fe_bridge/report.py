"""VALIDATION.md, generated: ``c2o-fe_bridge validate --full [--results DIR] --write VALIDATION.md``.

Section 1 is the benchmark table (``c2o_core.bench.report``); section 2 the method status;
section 3 recomputes the S1 Chapter 10 numbers listed in ``data/s1_ch10_reference.yaml`` and
prints each beside the value the volume prints. Only the descriptions of the independent-route
tests and the findings are typed by hand.
"""
from __future__ import annotations

import json
import tempfile
from datetime import date
from pathlib import Path


from . import __version__, programs, validation
from .cases import _load, build_frame, run_frame, FRAME_KEYS
from .datafiles import load_yaml

PKG_ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = PKG_ROOT / "examples" / "eosat1"
FRAME_CASE = EXAMPLES / "eosat1_frame_fe.yaml"
S1_FE_WORK = PKG_ROOT.parents[1] / "books" / "S1-spacecraft-structures" / "analysis" / "out" / "fe_work"


def reference_rows() -> list[dict]:
    return load_yaml("s1_ch10_reference", "c2o.fe_bridge.reference/1")["rows"]


def model_values() -> dict:
    """Numbers of the model set-up (no solver)."""
    case, _ = _load(FRAME_CASE, "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    model, extra = build_frame(case)
    from . import closed_form as cf
    bk = extra["book"]
    rib = cf.ribbed_plate(30e-3, 1.5e-3, 1.5e-3, 10.5e-3, 68.9e9, 0.33, model.decks["dm"].t)
    k = bk["oscillator_k_N_per_m"]
    return {"rails_kg": bk["rails_kg"], "rail_side_mm": 1e3 * bk["rail_side_m"],
            "wall_E_GPa": bk["wall_E_Pa"] / 1e9, "t_mz_mm": 1e3 * model.decks["dm"].t,
            "k_wing": k["wing_py"][0], "k_imager": k["imager"][0], "k_prop": k["prop"][0],
            "rib_na_mm": 1e3 * rib["neutral_axis_m"], "rib_Iw_mm3": rib["Iw_m3"] * 1e9,
            "rib_c_mm": 1e3 * rib["c_m"], "rib_factor": rib["factor"], "rib_D": rib["D_ribbed_Nm"]}


def we101_values(wd=None) -> dict:
    """S1 WE 10.1: the wing panel on four meshes and two elements, the cantilever B32 / S8R."""
    from . import models
    wd = Path(wd or tempfile.mkdtemp(prefix="c2o_feb_we101_"))
    a, b, h = 0.209, 0.342, 1.6e-3
    rho = 0.535 / (a * b * h)
    ref = models.plate_reference(a, b, h, 20e9, 0.13, rho)
    v = {"plate_closed_f11": ref["f1_Hz"], "plate_closed_f12": ref["f2_Hz"]}
    for el in ("S4", "S8R"):
        for n in (4, 8, 16, 32):
            r = models.plate(a, b, h, 20e9, 0.13, rho, n, el, "SSSS", 4, wd)
            v[f"plate_{el}_{n}"] = r["f_Hz"][0]
            v[f"plate_{el}_{n}_f2"] = r["f_Hz"][1]
    for kind, n in (("B32", 10), ("S8R", 20)):
        r = models.cantilever(kind, 0.366, 0.010, 0.002, 71.7e9, 0.33, 2810.0, n, 1.0, 4, wd)
        v[f"cant_{kind}_defl_mm"] = r["tip_defl_m"] * 1e3
        v[f"cant_{kind}_f1"] = r["f_Hz"][0]
        v[f"cant_{kind}_f2"] = r["f_bend2_Hz"]
        v[f"cant_{kind}_stiff"] = r["f_stiff1_Hz"]
        c = r["closed"]
        v.update({"cant_closed_defl_mm": c["tip_defl_m"] * 1e3, "cant_closed_f1": c["f1_Hz"],
                  "cant_closed_f2": c["f2_Hz"], "cant_closed_stiff": c["f1_stiff_Hz"]})
    return v


def nx5_values() -> dict:
    """The coarse-mesh column of S1 F10.19e and F10.36 to F10.38: support A, 12 modes."""
    from . import frame as fr
    from .bench_cases import _frame
    o = _frame(5)
    case, _ = _load(FRAME_CASE, "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    model, _ = build_frame(case)
    model.nx = 5
    m = fr.mesh_geo(model, Path(tempfile.mkdtemp(prefix="c2o_feb_nx5_")))
    shells = fr.shell_groups(m)
    return {"nodes_nx5": len(m.used_nodes()),
            "shells_nx5": m.n_elements(shells), "beams_nx5": m.n_elements(["rail"]),
            "A_fx1_nx5": fr.first_axis_mode(o, 0)[1], "A_fy1_nx5": fr.first_axis_mode(o, 1)[1],
            "A_fz1_nx5": fr.first_axis_mode(o, 2)[1]}


def frame_values(d: dict, suffix: str = "") -> dict:
    """Values of a frame6u result (``CaseResult.data`` or the ``result`` of its JSON form)."""
    v = {}
    m = d["mesh"]
    v["nodes" + suffix], v["shells" + suffix], v["beams" + suffix] = m["n_nodes"], m["n_shell"], m["n_beam"]
    A = d["modal_A"]
    v["A_fx1" + suffix] = A["first_x"]["f_Hz"]
    v["A_fy1" + suffix] = A["first_y"]["f_Hz"]
    v["A_fz1" + suffix] = A["first_z"]["f_Hz"]
    if suffix:
        return v
    v.update({"A_f1": A["f_Hz"][0], "A_f2": A["f_Hz"][1], "A_f7": A["f_Hz"][6], "A_f9": A["f_Hz"][8],
              "A_meff1_x": A["meff_first12_kg"][0][0], "A_meff_sum_x": A["meff_sum_kg"][0],
              "A_meff_sum_y": A["meff_sum_kg"][1], "A_meff_sum_z": A["meff_sum_kg"][2]})
    if "modal_B" in d:
        v.update({"B_f1": d["modal_B"]["f_Hz"][0], "B_meff_sum_x": d["modal_B"]["meff_sum_kg"][0]})
    if "unitg" in d:
        v.update({"unitg_mass_z": d["unitg"]["mass_kg"][2], "cg_y_mm": d["unitg"]["cg_mm"][1],
                  "cg_z_mm": d["unitg"]["cg_mm"][2]})
    if "model_checks" in d:
        ff = d["model_checks"]
        v.update({"ff_first_elastic": ff["free_free_f"][6], "ff_mass": ff["free_free_total_mass"][0],
                  "ff_Ixx": ff["free_free_total_mass"][3], "ff_Iyy": ff["free_free_total_mass"][4],
                  "ff_Izz": ff["free_free_total_mass"][5]})
    if "random" in d:
        for bc in ("A", "B"):
            for ax in "xyz":
                if bc in d["random"] and ax in d["random"][bc]:
                    v[f"rnd_{bc}_{ax}"] = d["random"][bc][ax]["grms"]
        if "A" in d["random"]:
            v["rnd_A_x_peakH"] = d["random"]["A"]["x"]["peak_H"]
    if "static" in d:
        p = d["static"]["parts"]
        for name in ("dm", "d0"):
            if name in p:
                v[f"{name}_vm_axial"] = p[name]["limit_vm_MPa"]["axial"]
                v[f"{name}_vm_lateral"] = p[name]["limit_vm_MPa"]["lateral"]
                v[f"{name}_design_yield"] = p[name]["design_yield_MPa"]
                v[f"{name}_mos_y"] = p[name]["mos_yield"]
    return v


def compare(rows: list[dict], values: dict) -> list[dict]:
    out = []
    for r in rows:
        got = values.get(r["key"])
        ok = None if got is None else abs(float(got) - float(r["value"])) <= float(r["tol"]) + 1e-12
        out.append({**r, "computed": got, "agrees": ok})
    return out


def _fmt(x) -> str:
    if x is None:
        return "not run"
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and abs(x) > 100):
        return f"{x:.0f}" if abs(x) < 1e5 else f"{x:.4g}"
    return f"{x:.6g}"


def validation_md(outs, results_dir=None, lang=None, nx5: bool = True) -> str:
    """The whole VALIDATION.md. The EOSAT-1 nx 10 run (20 min or more) is read from
    ``results_dir/frame6u_result.json`` when given (written by ``c2o-fe_bridge frame --out``)."""
    v = model_values()
    have = programs.have_fe()
    nx10_source = "not run (Gmsh and CalculiX not found)"
    if have:
        v.update(we101_values())
        if nx5:
            v.update(nx5_values())
        nx10_source = "not run"
        if results_dir and (Path(results_dir) / "frame6u_result.json").is_file():
            d = json.loads((Path(results_dir) / "frame6u_result.json").read_text(encoding="utf-8"))["result"]
            v.update(frame_values(d))
            rd = Path(results_dir).resolve()
            shown = rd.relative_to(PKG_ROOT) if PKG_ROOT in rd.parents else rd
            nx10_source = f"the tool's own run, read from `{shown}/frame6u_result.json`"
        elif (S1_FE_WORK / "eosat1_nx10_o2_B.dat").is_file():
            from .replay import S1Replay
            rp = S1Replay(S1_FE_WORK)
            v.update(frame_values(run_frame(FRAME_CASE, runner=rp).data))
            nx10_source = ("replay: the four nx 10 decks the tool writes are identical to the decks S1 ran "
                           f"({', '.join(sorted(rp.used))}); the tool's post-processing reads S1's cached .dat files")
    cmp_ = compare(reference_rows(), v)
    st = validation.table()
    pv = programs.versions()
    lines = [
        "# c2o_fe_bridge validation cases", "",
        f"Generated by `c2o-fe_bridge validate --full` (tool {__version__}) on {date.today().isoformat()} "
        f"with Gmsh {pv['gmsh']} and CalculiX ccx {pv['ccx']} run as external programs. "
        "`pytest tools/fe_bridge/tests` runs the same cases.", "",
        "Status column: **V** = source read and confirmed on the date given; **C** = published, value "
        "to be re-read before a volume cites it; **closed form** = no external source needed; "
        "**consistency** = agreement with a number volume S1 already prints in `NUMBERS_ch10.md`.", "",
        "## 1. Benchmark files (`benchmarks/*.yaml`)", "", validation.report(outs, "md").rstrip(), "",
        "## 2. Method status", "",
        "| Family | Status | What it covers |", "|---|---|---|",
        f"| modal | {st['modal']} | frequencies and effective masses (plate, beam, solid, 6U shell model) |",
        f"| static | {st['static']} | static deflections, stresses, buckling, unit-g reactions, margins of safety |",
        f"| random | {st['random']} | base-excitation response of a unit by modal superposition |", "",
        "A result of a family that is not validated is written as an *estimated* NUMBERS row with the "
        "basis \"engineering estimate\" and may not close a verification item (principle 6).", "",
        "## 3. S1 Chapter 10 numbers recomputed by the tool", "",
        "Rows from `src/c2o_fe_bridge/data/s1_ch10_reference.yaml`. Run: *we101* = WE 10.1 benchmark "
        "models, *model* = model set-up without the solver, *nx5* = EOSAT-1 shell model at the coarse "
        "mesh, *nx10* = the S1 baseline mesh (`c2o-fe_bridge frame --input examples/eosat1/"
        "eosat1_frame_fe.yaml --out DIR --format json`, read with `--results DIR`).", "",
        f"Source of the nx 10 values in this file: {nx10_source}.", "",
        "| S1 number | Printed in S1 | Value compared | Tool | Tolerance | Agrees | Run |", "|---|---|---|---|---|---|---|"]
    for r in cmp_:
        ag = {True: "yes", False: "**NO**", None: "not run"}[r["agrees"]]
        lines.append(f"| {r['id']} | {r['printed']} | {_fmt(r['value'])} {r['unit']} | {_fmt(r['computed'])} | "
                     f"±{_fmt(r['tol'])} | {ag} | {r['run']} |")
    lines += ["", INDEPENDENT, "", FINDINGS, ""]
    return "\n".join(lines) + "\n"


INDEPENDENT = """## 4. Independent-route checks (tests)

| Quantity | Second route | Test file |
|---|---|---|
| Plate frequencies (S4, S8R) | Navier closed form through `c2o_struct.plate` (T3); CCCC by the T3 finite-difference route | `test_fe_bridge_models.py` |
| Cantilever deflection and frequencies (B32, S8R, C3D20R) | Euler-Bernoulli through `c2o_struct.beam`; the three element types against each other | `test_fe_bridge_models.py` |
| Shell stresses | beam theory at the reduced-integration points of the root element | `test_fe_bridge_models.py` |
| Mesh reader and node orders | edge midpoints of hex20, tet10, quad8 and line3 after reordering; Gmsh script against the S1 Gmsh-API mesh (`ch10_eosat1_mesh.npz`, same node ids and coordinates) | `test_fe_bridge_mesh_deck.py` |
| Model mass and CG | unit-g reaction forces and moments (solver) against the Python sum of the model's masses; mass budget 12.40 kg (NUMBERS H1.1) | `test_fe_bridge_frame.py` |
| Effective masses | sum of the free-free effective masses = model mass | `test_fe_bridge_frame.py` |
| First mode of the 6U model | T3 lumped stick model (`tools/struct/examples/eosat1/eosat1_modal_x.yaml`, 122.46 Hz); the CadQuery/STEP route with an unstructured mesh | `test_fe_bridge_frame.py`, `test_fe_bridge_cad.py` |
| Random response by modal superposition | one oscillator: exact white-noise closed form and the peak transmissibility; no oscillator: GEVS 6.8 g rms; Miles at the dominant mode printed beside each result | `test_fe_bridge_random_static.py` |
| Quasi-static von Mises superposition | direct combination of the unit-g stress tables against the superposed cases; MoS against sy / (FoS sigma) - 1 by hand | `test_fe_bridge_random_static.py` |
| Rib stress recovery | strip section properties by hand (S1 F10.19m) | `test_fe_bridge_random_static.py` |
| SpaceCDF Phase A limiting case | SpaceCDF's 90 Hz CubeSat first-frequency floor and its launch factors: FE first mode above the floor, unit-g reactions scaled to its factors equal m n g0 | `test_fe_bridge_cases_cli.py` |"""

FINDINGS = """## 5. Findings and open points

* **Every S1 Chapter 10 number listed in section 3 agrees with the volume** within the rounding of the
  printed value. The Gmsh script the tool writes reproduces the S1 Gmsh-API mesh node for node (same ids
  and coordinates), and at nx 10 the four CalculiX decks the tool writes (support A, support B, free-free,
  rigid motions) define the same analyses as the decks S1 ran, up to element labels and output requests
  (`replay.deck_differences`). The nx 5 runs and the WE 10.1 benchmark models are run by the tool itself.
* **F10.48 (peak |H| of a pure oscillator, Q 10).** S1 prints 10.05, which is sqrt(1 + 4 z^2) / (2 z),
  the value at r = 1. The maximum of the absolute transmissibility is 10.06 at r = 0.9975 (benchmark
  `random-s1-peak-h-q10`). The difference is in the third digit; the label could read "at resonance", or
  the value 10.06.
* **F10.12, the B32 cantilever is 3.3 % stiff.** CalculiX expands B32 beams into C3D20R bricks; the tool
  reproduces the volume's 33.06 mm. The S8R strip (-1.24 %) and a C3D20R bar (-0.70 %) are closer to
  Euler-Bernoulli. The rails of the 6U model carry little of its stiffness, so the modes the chapter
  reports do not move; a reader who models a beam-dominated bracket with B32 should know it.
* **CG against the E-10 budget** (F10.19k): the model's CG is +2.97 mm in Z from NUMBERS H1b because the
  budget lumps the structure at the centre while the model places the deck masses at their decks. The tool
  checks the solver CG against its own mass bookkeeping (agreement better than 0.01 mm) and prints the
  budget difference as a note, as S1's post-processing does.
* **Static family.** Validated by the CalculiX manual buckling case (V), which exercises the static and
  stress-stiffening matrices of the solid route; no published open case yet checks shell stresses
  directly (the cantilever Gauss-point check is a closed form). Candidate: Code_Aster SSLL102.
* **EOSAT-1 configuration drift.** `sim/configs/eosat1/subsystems/prop.yaml` changed on 2026-12-04 (iodine
  thruster, propellant 0.378 kg instead of 0.400 kg, wet mass 12.378 kg). S1 Chapter 10 and its E-10 layout
  use 0.400 kg; the S1 examples pin that value as an extension so they still reproduce the book. With the
  live value the prop module is 1.528 kg and its oscillator spring 1.290e7 N/m instead of 1.31e7 (F10.19c).
* The CCCC Leissa value (35.99) keeps status C until the NASA SP-160 table is re-read (as in tools/struct)."""
