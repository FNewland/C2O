"""Factor sets, limit loads and margins of safety (S1 Ch. 4, NUMBERS H6 and N4)."""
import pytest

from struct_testutil import repo, book_out, examples  # noqa: F401
from c2o_struct.loads import factor_set, interaction_mos, limit_force
from c2o_core.units import g0


def test_ecss_chain_matches_hand_products():
    # independent route: the products written out by hand from Tables 4-1 to 4-3
    fs = factor_set("ecss", "test", km="early")
    assert (fs.dll_factor, fs.yield_factor, fs.ultimate_factor) == pytest.approx((1.25 * 1.2, 1.25 * 1.2 * 1.1, 1.25 * 1.2 * 1.25))
    c = factor_set("ecss", "test", km="correlated")
    assert (c.yield_factor, c.ultimate_factor) == pytest.approx((1.375, 1.5625))          # H6.3
    ao = factor_set("ecss", "analysis_only", km="early")
    assert (ao.yield_factor, ao.ultimate_factor) == pytest.approx((1.875, 3.0))           # H6.4
    j = factor_set("ecss", "test", km="early", kld="typical")
    assert (j.yield_factor, j.ultimate_factor) == pytest.approx((1.98, 2.25))             # S1 Ch. 7 factors
    assert factor_set("ecss", km=1.1).dll_factor == pytest.approx(1.25 * 1.1)


def test_gevs_and_nasa_tables():
    g = factor_set("gevs")
    assert (g.yield_factor, g.ultimate_factor, g.test_factor) == (1.25, 1.4, 1.25)       # H6.5
    n = factor_set("nasa-std-5001", model="protoflight")
    assert (n.yield_factor, n.ultimate_factor, n.test_factor) == (1.25, 1.4, 1.2)         # H6.6
    p = factor_set("nasa-std-5001", model="prototype")
    assert (p.yield_factor, p.ultimate_factor, p.test_factor) == (1.0, 1.4, 1.4)
    assert factor_set("gevs", "analysis_only").ultimate_factor == 2.6
    with pytest.raises(KeyError):
        factor_set("mil-std-1540")


def test_user_factor_file(tmp_path):
    f = tmp_path / "proj.yaml"
    f.write_text("schema: c2o.struct.factors/1\nstandards:\n  proj:\n    route: direct\n"
                 "    yield: {value: 1.5, clause: 'project rule 1', status: C}\n"
                 "    ultimate: {value: 2.0, clause: 'project rule 1', status: C}\n"
                 "    test_factor: {value: 1.3, clause: 'project rule 2', status: C}\n", encoding="utf-8")
    fs = factor_set("proj", source=str(f))
    assert fs.ultimate_factor == 2.0 and "[TO CONFIRM]" in fs.as_dict()["sources"][0]


def test_eosat1_rail_end_reproduces_s1(examples, book_out):
    r = examples("eosat1_loads_rail_end.yaml")
    assert r.data["mass_kg"] == pytest.approx(12.40)
    assert r.data["cases"]["axial limit"]["axial_N"] == pytest.approx(1216.0, abs=0.05)      # N4.15
    m = {(x["element"], x["factors"]): x for x in r.data["margins"]}
    b = m[("rail end 7075-T7351", "ECSS Phase B")]
    assert b["stress_MPa"] == pytest.approx(7.20, abs=0.005)                                 # N4.15, H6.7
    # independent route: MoS by hand from the printed stress and the typical allowables
    sig = 12.40 * 10 * g0 / 4 / 6.5e-3 ** 2
    assert b["mos_yield"] == pytest.approx(435e6 / (1.65 * sig) - 1, rel=1e-12)
    assert (round(b["mos_yield"], 1), round(b["mos_ultimate"], 1)) == (35.6, 36.4)           # N4.17
    c = m[("rail end 7075-T7351", "ECSS correlated")]
    assert (round(c["mos_yield"], 1), round(c["mos_ultimate"], 1)) == (43.0, 43.9)           # N4.18
    a = m[("rail end 7075-T7351", "ECSS analysis only")]
    assert (round(a["mos_yield"], 1), round(a["mos_ultimate"], 1)) == (31.2, 22.4)           # N4.19
    g = m[("rail end 7075-T7351", "GEVS protoflight")]
    assert (round(g["mos_yield"], 1), round(g["mos_ultimate"], 1)) == (47.4, 49.1)           # N4.21
    t6 = m[("rail end 7075-T6", "ECSS Phase B")]
    assert round(t6["mos_yield"], 1) == 41.4                                                 # H6.7 (41), N4.17 note
    assert r.passed
    w = book_out("ch04_factor_chain")["WE4_3"]
    assert b["mos_yield"] == pytest.approx(w["MoS"]["phaseB_test"]["MoS_y"], rel=1e-12)
    assert g["mos_ultimate"] == pytest.approx(w["MoS_u_gevs"], rel=1e-12)


def test_limit_force_and_interaction():
    assert limit_force(1.10, 10.0) == pytest.approx(107.9, abs=0.05)                         # N4.4
    assert interaction_mos([0.35, 0.40]) == pytest.approx(1 / 0.75 - 1)                       # N4.37 linear 0.33
    assert round(interaction_mos([0.5, 0.6], 2), 2) == 0.28                                   # N4.37 quadratic


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's Phase A launch_loads() factors run through the tool give its own limit forces.

    TOOL_MAP §0: one test runs the Phase B model at the SpaceCDF Phase A limiting case. SpaceCDF
    returns (6.0, 2.0) g for falcon_9 (a primary-payload envelope); S1 E-02 uses the dispenser
    values 10 / 17 g. The test records that difference so neither side drifts silently.
    """
    import re
    src = (repo / "design/packages/spacecdf-common/src/spacecdf_common/physics/structures.py").read_text(encoding="utf-8")
    ax, lat = (float(x) for x in re.search(r'"falcon_9":\s*\(([\d.]+),\s*([\d.]+)\)', src).groups())
    assert (ax, lat) == (6.0, 2.0)
    # SpaceCDF's values "include safety factor": the tool reproduces them as limit forces with
    # FoS = 1 (a direct factor set of 1.0), the Phase A limiting case
    from c2o_struct.loads import FactorSet, element_margins
    unity = FactorSet("Phase A envelope", "spacecdf", 1.0, 1.0, 1.0)
    F = limit_force(12.40, ax)
    assert F == pytest.approx(12.40 * ax * g0)
    em = element_margins("rail end", "spacecdf", F / 4 / 6.5e-3 ** 2, 435e6, 505e6, unity)
    assert em.mos_yield == pytest.approx(435e6 / (F / 4 / 6.5e-3 ** 2) - 1)
    assert 10.0 / ax > 1.6 and 17.0 / lat > 8      # S1 E-02 governs (S1 TOOLS.md §1 note)
