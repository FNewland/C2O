"""EOSAT-1 6U shell model (S1 WE 10.2 to 10.4) at nx 5, every analysis; nx 10 behind C2O_FE_SLOW."""
import json
import os
from pathlib import Path

import numpy as np
import pytest

from fe_bridge_testutil import EXAMPLES, S1, book_json
from c2o_fe_bridge.report import compare, frame_values, model_values, reference_rows


def test_model_setup_reproduces_s1(repo):
    rows = [r for r in compare(reference_rows(), model_values()) if r["run"] == "model"]
    assert len(rows) == 12 and all(r["agrees"] for r in rows), [r for r in rows if not r["agrees"]]


def test_mass_bookkeeping_independent(repo):
    """Model mass from areal densities, rails and units = E-08/E-10 budget 12.40 kg (NUMBERS H1.1),
    summed from the budget items directly."""
    from c2o_fe_bridge.cases import FRAME_KEYS, _load, build_frame
    case, _ = _load(EXAMPLES / "eosat1_frame_fe.yaml", "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    model, extra = build_frame(case)
    budget = 3.2 + 0.77 + (0.42 + 0.42 + 0.19 + 0.19 + 0.12 + 0.15) + 2 * 1.07 + 1.10 + 1.55 + 0.60 + 0.35 + 0.30 + 0.90
    assert model.mass() == pytest.approx(budget, abs=1e-9) and budget == pytest.approx(12.40)
    assert extra["book"]["decks"]["d0"]["areal_kg_m2"] == pytest.approx(0.3335 / (0.1 * 0.226))


def test_nx5_modes_match_book(frame5):
    d = frame5.data
    b = book_json("ch10_eosat1_fe")
    assert (d["mesh"]["n_nodes"], d["mesh"]["n_shell"], d["mesh"]["n_beam"]) == (2194, 741, 72)   # F10.19e
    v = frame_values(d, "_nx5")
    rows = [r for r in compare(reference_rows(), v) if r["run"] == "nx5"]
    assert rows and all(r["agrees"] for r in rows), [r for r in rows if not r["agrees"]]
    if b is None:
        pytest.skip("S1 cached outputs not present")
    m5 = b["mesh"]["5"]
    np.testing.assert_allclose(d["modal_A"]["f_Hz"][:8], m5["fA"], rtol=1e-6)
    np.testing.assert_allclose(d["modal_B"]["f_Hz"][:8], m5["fB"], rtol=1e-6)
    np.testing.assert_allclose(np.array(d["modal_A"]["meff_first12_kg"]), np.array(m5["meffA"]), atol=2e-6)
    for ax in "xyz":
        assert d["modal_A"][f"first_{ax}"]["f_Hz"] == pytest.approx(m5[f"f_{ax}1"], rel=1e-6)


def test_nx5_checks_and_mass(frame5):
    d = frame5.data
    failed = [c.name for c in frame5.checks if not c.passed]
    assert not failed
    assert d["unitg"]["mass_kg"] == pytest.approx([12.40] * 3, abs=1e-4)                  # F10.19i
    assert d["unitg"]["cg_mm"][1:] == pytest.approx([-5.14, 3.37], abs=0.005)             # F10.19k
    assert d["cg_python_mm"] == pytest.approx(d["unitg"]["cg_mm"], abs=1e-3)
    ff = d["model_checks"]["free_free_f"]
    assert sum(f < 1.0 for f in ff) == 6 and ff[6] == pytest.approx(127.8, abs=0.05)      # F10.19f
    # free-free total effective mass = model mass (the second route of F10.19j)
    assert d["model_checks"]["free_free_total_mass"][0] == pytest.approx(12.40, rel=1e-3)
    # CG against the E-10 budget differs by the deck split (S1 post-processing: +2.96 mm in Z)
    assert d["cg_vs_budget_mm"][2] == pytest.approx(2.97, abs=0.02)


def test_nx5_hand_comparison(frame5):
    c = frame5.data["compare"]
    assert c["f_hand_Hz"] == pytest.approx(122.46, abs=0.01)
    assert abs(c["diff_pct"]) < 3.0


def test_nx5_random_and_margins(frame5):
    d = frame5.data
    rnd = d["random"]
    assert rnd["input_grms"] == pytest.approx(8.19, abs=0.005)                            # S1 E-03
    for bc in ("A", "B"):
        for ax, r in rnd[bc].items():
            assert 0.6 < r["grms"] / r["miles_at_dominant_grms"] < 1.3, (bc, ax)
    st = d["static"]
    fs = st["factors"]
    assert (fs["yield"], fs["ultimate"]) == pytest.approx((1.65, 1.875))                  # S1 H6
    for name, p in st["parts"].items():
        sy = 241e6 if "6061" in p["material"] else None
        assert p["mos_yield"] == pytest.approx(sy / (1.65 * p["applied_limit_MPa"] * 1e6) - 1)
        assert p["applied_limit_MPa"] == pytest.approx(p["recovery_factor"] * max(p["limit_vm_MPa"].values()))
    assert st["parts"]["dm"]["recovery_factor"] == pytest.approx(2.93, abs=0.005)        # F10.19m


def test_nx5_numbers_rows(frame5, tmp_path):
    from c2o_core.numbers import write_numbers_md
    from c2o_fe_bridge.validation import status
    p = write_numbers_md(frame5.rows, tmp_path / "NUMBERS.md")
    text = p.read_text(encoding="utf-8")
    assert "c2o_fe_bridge" in text and "first mode, support A" in text
    kinds = {r.label: r.kind for r in frame5.rows}
    want = "calculated" if status("modal") != "engineering estimate" else "estimated"
    assert kinds["first mode, support A (rail ends: the eight rail-end nodes held in translation)"] == want


def test_nx10_decks_and_results_are_s1s(fe, tmp_path):
    """nx 10: the four decks the tool writes (support A, support B, free-free, rigid motions) are
    the decks S1 ran, and the tool's post-processing of those runs gives every nx 10 number of
    S1 WE 10.2 to 10.4 in data/s1_ch10_reference.yaml."""
    from c2o_fe_bridge.cases import run_frame
    from c2o_fe_bridge.replay import S1Replay
    fe_work = S1 / "analysis" / "out" / "fe_work"
    if not (fe_work / "eosat1_nx10_o2_B.dat").is_file():
        pytest.skip("S1 cached FE runs not present")
    rp = S1Replay(fe_work)
    r = run_frame(EXAMPLES / "eosat1_frame_fe.yaml", runner=rp, workdir=tmp_path)
    assert sorted(rp.used) == ["eosat1_ff_nx10", "eosat1_nx10_o2_A", "eosat1_nx10_o2_B", "eosat1_rb_nx10"]
    rows = [x for x in compare(reference_rows(), frame_values(r.data)) if x["run"] == "nx10"]
    assert len(rows) >= 30
    assert not [(x["id"], x["key"], x["computed"], x["value"]) for x in rows if not x["agrees"]]
    assert r.passed


def test_replay_refuses_a_different_deck(fe, tmp_path):
    from c2o_fe_bridge.programs import SolverError
    from c2o_fe_bridge.replay import S1Replay, deck_differences
    fe_work = S1 / "analysis" / "out" / "fe_work"
    inp = fe_work / "eosat1_ff_nx10.inp"
    if not inp.is_file():
        pytest.skip("S1 cached FE runs not present")
    text = inp.read_text(encoding="utf-8")
    assert deck_differences(text, text) == []
    changed = text.replace("*SHELL SECTION,ELSET=EDM,MATERIAL=MDM\n", "*SHELL SECTION,ELSET=EDM,MATERIAL=MDM\n9.9e-3\n**", 1)
    assert deck_differences(changed, text)
    with pytest.raises(SolverError, match="not S1's"):
        S1Replay(fe_work)("frame_ff_nx10", changed, tmp_path)


def test_nx10_full_run():
    """The tool's own nx 10 run against S1. By default the recorded run in
    examples/eosat1/results_nx10 (2026-12-04, 535 s); C2O_FE_SLOW=1 runs it again (20 min or more
    on two cores), C2O_FE_NX10_RESULTS=DIR reads another run's frame6u_result.json."""
    if os.environ.get("C2O_FE_SLOW") == "1":
        from c2o_fe_bridge.cases import run_frame
        d = run_frame(EXAMPLES / "eosat1_frame_fe.yaml").as_dict()["result"]
    else:
        res_dir = Path(os.environ.get("C2O_FE_NX10_RESULTS") or EXAMPLES / "results_nx10")
        doc = json.loads((res_dir / "frame6u_result.json").read_text(encoding="utf-8"))
        assert doc["passed"] and doc["programs"]["ccx"] and doc["version"]
        d = doc["result"]
    rows = [r for r in compare(reference_rows(), frame_values(d)) if r["run"] == "nx10"]
    assert len(rows) == 35
    assert not [(r["id"], r["key"], r["computed"], r["value"]) for r in rows if not r["agrees"]]
