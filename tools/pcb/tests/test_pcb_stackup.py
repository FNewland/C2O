"""Stack-up geometry, symmetry, KiCad stackup block, EOSAT-1 stack-up cases."""
import pytest

from pcb_testutil import EXAMPLES, MM
from c2o_pcb import sexpr
from c2o_pcb.cases import load_stackup, run_case
from c2o_pcb.stackup import Layer, Stackup


def _four():
    return Stackup([Layer("T", "copper", 35e-6, "signal"), Layer("p", "prepreg", 0.2 * MM),
                    Layer("G", "copper", 35e-6, "plane"), Layer("c", "core", 1.0 * MM),
                    Layer("P", "copper", 35e-6, "plane"), Layer("p2", "prepreg", 0.2 * MM),
                    Layer("B", "copper", 35e-6, "signal")])


def test_geometry_and_symmetry():
    st = _four()
    assert st.thickness == pytest.approx(1.54 * MM)
    g = st.geometry("T")
    assert g.kind == "microstrip" and g.h == pytest.approx(0.2 * MM) and g.ref_planes == ("G",)
    assert st.symmetric()[0]
    st.layers[0].thickness = 70e-6
    ok, issues = st.symmetric()
    assert not ok and "70 um" in issues[0]
    with pytest.raises(ValueError):
        st.geometry("p")


def test_in_plane_conductance_by_hand():
    st = _four()
    by_hand = 390 * (0.3 * 35e-6 * 2 + 0.9 * 35e-6 * 2) + 0.3 * (0.2 + 1.0 + 0.2) * MM
    assert st.in_plane_conductance() == pytest.approx(by_hand, rel=1e-12)


def test_kicad_stackup_block_parses():
    tree = sexpr.parse(_four().kicad_stackup())
    cu = [x for x in sexpr.find_all(tree, "layer") if sexpr.find(x, "type")[1] == "copper"]
    assert [x[1] for x in cu] == ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]


def test_pdm_stackup_example():
    r = run_case(EXAMPLES / "pdm_stackup.yaml")
    assert r.passed
    assert r.data["thickness_mm"] == pytest.approx(1.61, abs=1e-4)      # 2 oz = 70.0024 um
    can = next(c for c in r.data["controlled"] if c["name"] == "CAN_120")
    assert can["field_solver_ohm_corrected"] == pytest.approx(120, rel=0.005)
    se = next(c for c in r.data["controlled"] if c["name"] == "SE_50")
    assert se["field_solver_ohm"] == pytest.approx(50, rel=0.01)


def test_obc_stackup_example_finds_s6_asymmetry():
    st = load_stackup(EXAMPLES / "obc_stackup.yaml")
    assert st.geometry("L3").kind == "stripline_asym"
    assert st.thickness == pytest.approx(1.381e-3, abs=1e-9)        # S6 Fig. 13.3: about 1.38 mm
    r = run_case(EXAMPLES / "obc_stackup.yaml")
    sym = next(c for c in r.checks if "symmetric" in c.name)
    assert not sym.passed and "L2 35 um vs L7 70 um" in sym.detail    # finding F-PCB-3 for S6
    assert all(c.passed for c in r.checks if c is not sym)
