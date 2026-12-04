"""CadQuery front end: STEP export, STEP meshing, the same model by an unstructured mesh."""
import pytest

from fe_bridge_testutil import EXAMPLES
from c2o_fe_bridge import cad
from c2o_fe_bridge import frame as fr
from c2o_fe_bridge.cases import FRAME_KEYS, _load, build_frame, run_frame


def _model(name):
    case, _ = _load(EXAMPLES / name, "c2o.fe_bridge.frame6u/1", FRAME_KEYS)
    return build_frame(case)


def test_windows_layout_without_cadquery():
    g = cad.FrameGeometry(0.1, 0.226, [-0.183, 0.0, 0.183], 0.015)
    w = g.windows()
    assert len(w) == 8                         # one per wall bay
    name, (s0, s1), (z0, z1) = w[0]
    assert (s1 - s0) == pytest.approx(0.07) and (z1 - z0) == pytest.approx(0.153)
    model, _ = _model("eosat1_frame_cad_windows.yaml")
    assert model.mass() == pytest.approx(12.40, abs=1e-9)      # frame mass smeared on the net wall area
    assert model.wall_area("px") == pytest.approx(0.226 * 0.366 - 2 * 0.196 * 0.153)


def test_step_files_and_mesh(cadquery_ok, tmp_path):
    import cadquery as cq
    model, extra = _model("eosat1_frame_cad.yaml")
    g = cad.FrameGeometry(model.X, model.Y, model.levels, None, deck_t=[0.006, 0.003, 0.003])
    mid = cad.midsurface_step(g, tmp_path / "mid.step")
    sol = cad.solid_step(g, tmp_path / "solid.step")
    shape = cq.importers.importStep(str(sol))
    assert len(shape.solids().vals()) == 4 + 4 + 3
    bb = shape.val().BoundingBox()
    assert (bb.xlen, bb.ylen, bb.zlen) == pytest.approx((100.0, 226.0, 366.0), abs=1e-6)   # mm
    model.nx = 5
    mesh = fr.mesh_step(model, mid, tmp_path)
    assert set(mesh.parents) == {"dm", "d0", "dp", "my", "px", "py", "mx", "rail"}
    assert sum(len(mesh.groups[g]) for g in mesh.parents["rail"]) >= 4 * 2


def test_cadquery_route_same_model(cadquery_ok, tmp_path):
    """Unstructured STEP mesh against the scripted transfinite mesh: first mode and mass."""
    r = run_frame(EXAMPLES / "eosat1_frame_cad.yaml", nx=5, n_modes=12, quick=True, workdir=tmp_path)
    d = r.data
    assert d["mesh"]["route"] == "cadquery" and d["cad"]["solid_step"].endswith("frame_solid.step")
    assert d["unitg"]["mass_kg"][2] == pytest.approx(12.40, abs=1e-3)
    assert d["modal_A"]["first_x"]["f_Hz"] == pytest.approx(123.86, rel=0.01)    # geo route nx 5 (F10.36)
    assert d["static"]["parts"]["dm"]["mos_yield"] > 0                        # fed back to T3 margins
    assert all(c.passed for c in r.checks if "MoS" in c.name or "mass" in c.name)


def test_cadquery_windows_design_study(cadquery_ok, tmp_path):
    r = run_frame(EXAMPLES / "eosat1_frame_cad_windows.yaml", nx=5, n_modes=12, quick=True, workdir=tmp_path)
    d = r.data
    assert d["unitg"]["mass_kg"][2] == pytest.approx(12.40, abs=1e-3)
    assert d["model"]["window_area_m2"]["px"] == pytest.approx(2 * 0.196 * 0.153)
    assert max(d["mesh"]["spider_snap_mm"].values()) < 25.0
    assert d["modal_A"]["f_Hz"][0] > 40.0                                      # E-07 launcher minimum
