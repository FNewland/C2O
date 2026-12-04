"""Network loading, lumping, variants and export."""
import numpy as np
import pytest

from c2o_thermnet.export import esatan_text
from c2o_thermnet.network import Link, Network, NetworkError, Surface, from_spec


def test_eosat1_network_counts(net):
    s = net.summary()
    assert (s["nodes"], s["conductors"], s["radiative"], s["surfaces"]) == (16, 18, 7, 10)    # S2 N1
    assert s["C_total_J_per_K"] == pytest.approx(10939.2, abs=0.1)
    assert net.C[net.idx["battery"]] == 540 and net.C[net.idx["structure"]] == pytest.approx(2867.2)
    px = [x for x in net.surfaces if x.node == "panel_px"][0]
    assert (px.alpha, px.eps) == pytest.approx((0.7102, 0.86890), abs=5e-5)                  # S2 Ch. 3
    assert "tcs.yaml" in net.source


def test_lump_and_drop(net):
    wings = ["wing_py", "wing_my"]
    body = net.lump({"body": [n for n in net.names if n not in wings]}, drop=wings)
    assert body.names == ["body"] and body.C[0] == pytest.approx(9013.2)
    assert body.conductors == [] and body.emit[0] == pytest.approx(0.247041, abs=1e-6)
    two = net.lump({"bus": ["structure", "obc", "aocs"]})
    assert "bus" in two.names and "obc" not in two.names
    g_panel = sum(lk.value for lk in two.conductors if "bus" in (lk.a, lk.b) and "panel_px" in (lk.a, lk.b))
    assert g_panel == pytest.approx(1.5)
    with pytest.raises(NetworkError):
        net.lump({"a": ["obc"], "b": ["obc"]})


def test_copy_with_and_stowed(net):
    hot = net.copy_with(all_g=1.2)
    assert hot.G.sum() == pytest.approx(1.2 * net.G.sum())
    st = net.copy_with(stowed=True)
    assert all(s.wing is None for s in st.surfaces)
    assert [lk.value for lk in st.conductors if lk.label == "wing_py-panel_py"] == [1.0]
    e = net.copy_with(all_eps=2.0)
    assert max(s.eps for s in e.surfaces) == 0.99


def test_spec_errors():
    base = {"nodes": [{"name": "a", "capacitance_j_per_k": 1}], "conductors": [], "surfaces": []}
    from_spec(base)
    with pytest.raises(NetworkError, match="unknown keys"):
        from_spec({**base, "colour": 1})
    with pytest.raises(NetworkError):
        from_spec({**base, "conductors": [{"a": "a", "b": "z", "g_w_per_k": 1}]})
    with pytest.raises(NetworkError, match="sum"):
        from_spec({**base, "surfaces": [{"node": "a", "normal": [0, 0, 1], "area_m2": 1,
                                          "coatings": [{"fraction": 0.5, "alpha": 0.1, "epsilon": 0.9}]}]})


def test_esatan_export(net):
    txt = esatan_text(net)
    assert txt.count("    D") == 16 and "GL(2, 1) = 1.5;" in txt and "GR(" in txt and txt.strip().endswith("$ENDMODEL")
