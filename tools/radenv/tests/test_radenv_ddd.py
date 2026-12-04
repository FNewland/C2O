"""Displacement damage: NIEL tables, cell DDD, data-sheet interpolation, detector DDEF."""
import numpy as np
import pytest

from radenv_testutil import book_json, case
from c2o_radenv import ddd, dose


def test_niel_tables():
    assert ddd.niel_e_1mev("GaAs") == pytest.approx(2.40e-5)
    assert float(ddd.niel(10.0, "p", "GaAs")) / ddd.niel_e_1mev() == pytest.approx(274.58, rel=1e-3)   # D3 8-12
    assert float(ddd.niel(40.0, "p", "GaAs")) == pytest.approx(0.00422)          # misprint corrected
    assert float(ddd.niel(0.0, "p", "Si")) == 0.0


def test_cell_case_reproduces_d3(d3):
    b = book_json(d3, "ch08_ddd_solar.out.json")
    r = case("eosat1_ddd_cell.yaml")
    for k, bk in (("3yr_0.95", "3yr_0.95_rear0.625"), ("2yr_0.95", "2yr_0.95_rear0.625")):
        c = r.data[k]["cell"]
        bb = b["cases"][bk]
        # trapped terms exact; solar term carries the 1-in-10 080 L-sample difference
        for q in ("p", "e"):
            for side in ("front", "rear"):
                assert c["components_MeV_g"][q][side] == pytest.approx(bb["components_MeV_g"][q][side], rel=1e-8)
        assert c["DDD_MeV_g"] == pytest.approx(bb["DDD_MeV_g"], rel=1e-3)
        assert c["remaining_factor"] == pytest.approx(bb["remaining_factor"], abs=2e-6)
    assert r.data["datasheet_fit"]["C"] == pytest.approx(b["fit_C_phix"][0], rel=1e-6)
    t = r.data["3yr_0.95"]["detector"]["2.5 mm Al"]["TNID_MeV_g"]
    assert t == pytest.approx(b["ccd_3yr_2.5mm"]["TNID_MeV_g"], rel=1e-3)


def test_normal_incidence_bound_and_bare_cell():
    env = dose.environment(3.0, 0.95)
    sp = env["p"]
    slab = ddd.slab_ddd(sp, 0.0223, "Pyrex")
    # normal incidence only (mu = 1): shortest path -> more damage than the cosine-averaged slab
    Eg, dF, _ = sp.differential()
    from c2o_radenv import stopping
    Er = stopping.table("pstar", "Pyrex").residual(Eg, 0.0223)
    m = Er > 0.1                       # D3 integrates over the penetrating part of the grid only
    normal = 0.5 * np.trapezoid(dF[m] * ddd.niel(Er[m], "p", "GaAs"), Eg[m])
    assert normal > slab
    assert normal == pytest.approx(2.77e7, rel=5e-3)                          # D3 8-4 second route
    bare = ddd.slab_ddd(sp, 1e-6, "Pyrex")
    assert bare / slab == pytest.approx(122, rel=0.01)                         # D3 8-13


def test_datasheet_interpolation():
    cd = ddd.CellDegradation([0, 1e14, 1e15], [1.0, 0.95, 0.85])
    assert cd.remaining(0) == 1.0 and cd.remaining(5e13) == pytest.approx(0.975)
    assert cd.remaining(10 ** 14.5) == pytest.approx(0.90)
    with pytest.raises(ValueError):
        ddd.CellDegradation([1e13, 1e14], [0.99, 0.95])
