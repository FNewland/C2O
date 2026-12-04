"""Mesh reader, Gmsh -> CalculiX node orders, deck writers, result readers."""
import numpy as np
import pytest

from fe_bridge_testutil import S1_OUT
from c2o_fe_bridge import deck, geo, programs, results
from c2o_fe_bridge.mesh import ORDER, ccx_connectivity, nearest, read_msh22

# ccx edge (midside node index: corner pair) for each element kind
CCX_EDGES = {
    "hex20": {8: (0, 1), 9: (1, 2), 10: (2, 3), 11: (3, 0), 12: (4, 5), 13: (5, 6), 14: (6, 7), 15: (7, 4),
              16: (0, 4), 17: (1, 5), 18: (2, 6), 19: (3, 7)},
    "tet10": {4: (0, 1), 5: (1, 2), 6: (2, 0), 7: (0, 3), 8: (1, 3), 9: (2, 3)},
    "quad8": {4: (0, 1), 5: (1, 2), 6: (2, 3), 7: (3, 0)},
    "line3": {1: (0, 2)},
}


def _check_midpoints(raw, kind):
    els = [e for e in raw.elements if e.kind == kind]
    assert els, kind
    for e in els[:200]:
        c = ccx_connectivity(e)
        x = {i: np.array(raw.nodes[n]) for i, n in enumerate(c)}
        for mid, (a, b) in CCX_EDGES[kind].items():
            np.testing.assert_allclose(x[mid], 0.5 * (x[a] + x[b]), atol=1e-12)


def test_node_orders(fe, tmp_path):
    raw = read_msh22(programs.run_gmsh("bar", geo.solid_bar(1.0, 1.5, 4.0, 2, 2, 4), tmp_path, 3))
    _check_midpoints(raw, "hex20")
    tet = ('SetFactory("OpenCASCADE");\nBox(1) = {0, 0, 0, 1, 2, 3};\nMesh.MeshSizeMax = 0.8;\n'
           'Mesh.ElementOrder = 2;\nPhysical Volume("v", 1) = {1};\n')
    _check_midpoints(read_msh22(programs.run_gmsh("tet", tet, tmp_path, 3)), "tet10")
    s, _ = geo.box6u(0.1, 0.226, [-0.183, 0.0, 0.183], 4)
    raw = read_msh22(programs.run_gmsh("box", s, tmp_path))
    _check_midpoints(raw, "quad8")
    _check_midpoints(raw, "line3")
    assert ORDER["line3"] == [0, 2, 1]


def test_box_script_reproduces_the_s1_api_mesh(fe, tmp_path):
    """The .geo script gives the node ids and coordinates of S1's Gmsh-API mesh (nx 10)."""
    npz = S1_OUT / "ch10_eosat1_mesh.npz"
    if not npz.is_file():
        pytest.skip("S1 cached mesh not present")
    d = np.load(npz)
    s, groups = geo.box6u(0.100, 0.226, [-0.183, 0.0, 0.183], 10)
    raw = read_msh22(programs.run_gmsh("box", s, tmp_path))
    mine = np.array([raw.nodes[int(i)] for i in d["ids"]])
    assert len(raw.nodes) == len(d["ids"]) == 9135
    np.testing.assert_allclose(mine, d["xyz"], atol=1e-12)
    assert sum(len(v) for v in raw.by_physical(2).values()) == 3066          # F10.19e
    assert len(raw.by_physical(1)["rail"]) == 144
    assert set(groups) == {"d0", "d1", "d2", "my", "px", "py", "mx"}


def test_deck_writers():
    txt = deck.elements("C3D20R", "E", {1: list(range(1, 21))})
    lines = txt.splitlines()
    assert lines[1].endswith(",") and lines[1].count(",") == 16 and lines[2] == "16,17,18,19,20"
    assert deck.nset("N", range(1, 14)).count("\n") == 3
    gn, txt, gset, nxt = deck.ground_springs({5: ((1, 2), (0.0, 0.0, 0.0))}, 10, 100)
    assert gset == [100] and nxt == 12 and txt.count("SPRING2") == 2
    assert "*FREQUENCY\n12,-1\n" in deck.frequency_step(12, shift=-1.0)
    with pytest.raises(ValueError):
        geo.rect_plate(1, 1, 2, 2, order=3)


def test_result_readers():
    dat = """
     E I G E N V A L U E   O U T P U T

 MODE NO    EIGENVALUE                       FREQUENCY
                                     REAL PART            IMAGINARY PART
                           (RAD/TIME)      (CYCLES/TIME     (RAD/TIME)

      1   0.3947842E+05   0.1986918E+03   0.3162278E+02   0.0000000E+00

     P A R T I C I P A T I O N   F A C T O R S

 MODE NO.   X-COMPONENT     Y-COMPONENT     Z-COMPONENT     X-ROTATION      Y-ROTATION      Z-ROTATION

      1   0.1000000E+01   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00

     E F F E C T I V E   M O D A L   M A S S

 MODE NO.   X-COMPONENT     Y-COMPONENT     Z-COMPONENT     X-ROTATION      Y-ROTATION      Z-ROTATION

      1   0.1000000E+01   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00

     T O T A L   E F F E C T I V E   M A S S

              0.1000000E+01   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00   0.0000000E+00

 forces (fx,fy,fz) for set NGROUND and time  0.1000000E+01

      7  1.000000E+00 -2.000000E+00  3.000000E+00
"""
    st = results.frequencies(dat)[0]
    assert st["f"].tolist() == [31.62278] and st["meff"][0][0] == 1.0 and st["total_mass"][0] == 1.0
    assert results.forces(dat)[0] == {7: [1.0, -2.0, 3.0]}
    s = np.array([[100.0, 0, 0, 0, 0, 0], [0, 0, 0, 10.0, 0, 0]])
    np.testing.assert_allclose(results.von_mises(s), [100.0, np.sqrt(3) * 10.0])
    assert results.buckling_factors("B U C K L I N G   F A C T O R   O U T P U T\n MODE NO\n\n 1 0.5E+03\n") == [500.0]


def test_nearest_ties_go_to_lowest_id():
    nodes = {3: (1.0, 0, 0), 2: (-1.0, 0, 0), 9: (0, 5, 0)}
    assert nearest(nodes, [(0, 0, 0), (0, 4, 0)]) == [2, 9]
