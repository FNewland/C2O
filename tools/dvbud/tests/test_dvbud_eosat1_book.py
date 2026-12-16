"""EOSAT-1 example cases against books/S5, the book's own routines, and the SpaceCDF Phase A
limiting case (TOOL_MAP section 0)."""
import math
import sys

import pytest

from dvbud_testutil import EXAMPLES, load_book_module
from c2o_dvbud import lifetime as L
from c2o_dvbud import manoeuvres as M
from c2o_dvbud import spacecdf
from c2o_dvbud.benchfns import _case
from c2o_dvbud.blowdown import BlowdownSystem
from c2o_dvbud.validation import EOSAT1_ROWS
from c2o_core.constants import R_EARTH_EQ

S5 = "books/S5-orbit-determination-control-propulsion/analysis"


@pytest.mark.parametrize("row", EOSAT1_ROWS, ids=lambda r: f"{r[0]} {r[1]}")
def test_eosat1_number_reproduced(repo, row):
    num, quantity, value, unit, case, get, tol = row
    got = get(_case(case).data)
    assert got == pytest.approx(value, abs=tol * (1 + 1e-9)), f"S5 {num} {quantity}: {got} vs {value} {unit}"


def test_example_checks_pass(repo):
    for name in ("eosat1_budget.yaml", "s5_former_monoprop_budget.yaml",
                 "s5_former_monoprop_blowdown.yaml", "eosat1_disposal.yaml",
                 "eosat1_natural_decay.yaml"):
        res = _case(name)
        assert res.passed, [(str(c.name), str(c.detail)) for c in res.checks if not c.passed]
    d = _case("eosat1_disposal.yaml").data
    # the configuration's sizing case: 513 x 390 km re-enters in 4.2 yr < 5 at solar minimum
    assert d["propulsive"]["residual_lifetime_yr"]["exp_min"] < 5.0
    # but the sustained F10.7 = 70 bound does not (S5 Ch 15 teaching point)
    assert d["propulsive"]["residual_lifetime_yr"]["msis_F70"] > 5.0
    # partial disposal: the last burn lands on 390 km (S5 15-10, six burns in the former case)
    assert d["propulsive"]["partial"][-1]["perigee_km"] == pytest.approx(390.0, abs=1e-6)
    df = _case("s5_former_monoprop_disposal.yaml").data
    assert df["propulsive"]["partial"][-1]["perigee_km"] == pytest.approx(390.0, abs=1e-6)


def test_iodine_budget_matches_the_design_note(repo):
    """docs/compliance/EOSAT1_IODINE_BASELINE.md: 0.8 mN, 1165 s, 378 g of iodine; the arc
    loss of 460 disposal arcs is 34.32 -> 35.60 m/s; capability ~337 m/s on the usable load."""
    d = _case("eosat1_budget.yaml").data
    assert d["system"]["type"].startswith("electric")
    assert d["system"]["thrust_N"] == pytest.approx(0.8e-3)
    assert d["system"]["isp_s"] == pytest.approx(1165.0)
    disp = [b for b in d["propellant_check"]["burns"]
            if b["line"].startswith("End-of-life") and not b["margin_share"]]
    assert len(disp) == 460
    loss = sum(b.get("loss_dv_m_s", 0.0) for b in disp)
    # (1 - sinc)/2 of each ~1150 s arc: ~3.4 % of 34.32 m/s (the note's 0.964 efficiency)
    assert loss == pytest.approx(1.2, rel=0.1)
    assert d["capability"]["blowdown_floor"]["capability_m_s"] == pytest.approx(336.6, abs=1.0)
    assert d["capability"]["blowdown_floor"]["margin_m_s"] > 200.0
    assert not d["propellant_check"]["exhausted"]


def test_book_blowdown_routines_agree(repo):
    """books/S5 ch09_common.blowdown_state / spend (time-stepped) against the tool."""
    sys.path.insert(0, str(repo / S5))
    try:
        c = load_book_module(str(repo / S5 / "ch09_common.py"), "ch09_common")
    finally:
        sys.path.remove(str(repo / S5))
    # The book routine models the FORMER monopropellant module; feed it the inline values
    # the S5 teaching case carries (the current prop.yaml is the iodine thruster).
    import yaml
    prop = yaml.safe_load((EXAMPLES / "s5_former_monoprop_budget.yaml").read_text())["propulsion"]
    s = BlowdownSystem.from_prop_yaml(prop)
    for m_p in (0.4, 0.255, 0.1, 0.0):
        p, isp, f = c.blowdown_state(prop, m_p)
        assert (p * 1e5, isp, f) == pytest.approx(s.state(m_p), rel=1e-12)
    m_after, t = c.spend(prop, 0.255, 5.72, dt=0.01)
    b = s.burn(0.255, 5.72)
    assert m_after == pytest.approx(b.m_p_after, rel=1e-3) and t == pytest.approx(b.t, rel=1e-3)
    assert c.r_prop() == pytest.approx(R_EARTH_EQ + 513e3)


def test_book_lifetime_routines_converge_to_tool(repo):
    """ch05 life_circular (midpoint, 500 m steps) agrees with the tool to 0.1 %; the ch15
    eccentric Euler routine is 0.1-0.3 % high and moves to the tool when its step is cut."""
    pytest.importorskip("scipy")
    if not spacecdf.available():
        pytest.skip("spacecdf_common not available (ch05_lifetime imports it)")
    sys.path.insert(0, str(repo / S5))
    try:
        b5 = load_book_module(str(repo / S5 / "ch05_lifetime.py"), "ch05_lifetime")
    finally:
        sys.path.remove(str(repo / S5))
    smin = L.Exponential("solar_minimum")
    tool_c = L.lifetime_circular(513e3, 77.9, smin).years
    assert b5.life_circular(513.0, 77.9, lambda h, t: b5.rho_exp(h, 0.35)) == pytest.approx(tool_c, rel=1e-3)
    assert b5.rho_exp(513.0, 0.35) == pytest.approx(smin.rho(513e3), rel=1e-12)

    def euler(hp_km, cap_m, cap_s):           # the ch15_disposal.life_ecc scheme, step made a parameter
        rp, ra = b5.RE + hp_km * 1e3, b5.RE + 513e3
        a, e, t = 0.5 * (rp + ra), (ra - rp) / (ra + rp), 0.0
        while (a * (1 - e) - b5.RE) / 1e3 > 120.0:
            da, de = b5.gauss_avg_rates(a, e, 77.9, lambda h: b5.rho_exp(h, 0.35), n_pts=90)
            dt = min(cap_s, cap_m / abs(da))
            a += da * dt
            e = max(0.0, e + de * dt)
            t += dt / 3.15576e7
        return t
    tool_e = L.lifetime_eccentric(390e3, 513e3, 77.9, smin).years
    coarse, fine = euler(390.0, 400.0, 2 * 86400.0), euler(390.0, 100.0, 0.5 * 86400.0)
    assert coarse == pytest.approx(4.176, abs=5e-4)                 # the value behind S5 15-4 (4.18)
    assert abs(fine - tool_e) < abs(coarse - tool_e) / 2           # converges towards the tool
    assert tool_e == pytest.approx(4.169, abs=5e-4)


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's Phase A propulsion and orbit helpers at their own inputs equal the tool."""
    if not spacecdf.available():
        pytest.skip("spacecdf_common not available")
    from spacecdf_common.physics import orbit as so
    from spacecdf_common.physics import propulsion as sp
    re_ = so.BODIES["earth"]["radius"]
    mu = so.BODIES["earth"]["mu"]
    dv1, dv2 = so.delta_v_hohmann(513.0, 390.0)
    t1, t2, _ = M.hohmann(re_ + 513e3, re_ + 390e3, mu)
    assert (dv1, dv2) == pytest.approx((t1, t2), rel=1e-12)
    assert so.delta_v_deorbit(513.0, 390.0) == pytest.approx(M.perigee_lowering(re_ + 513e3, re_ + 390e3, mu),
                                                             rel=1e-12)
    # SpaceCDF uses the WGS-84 radius since December 2026, as EOSAT-1 does: 34.32 m/s (it gave 34.37
    # with the mean radius of 6371 km)
    assert so.delta_v_deorbit(513.0, 390.0) == pytest.approx(34.32, abs=0.005)
    assert so.delta_v_plane_change(7605.0, 0.05) == pytest.approx(M.plane_change(7605.0, math.radians(0.05)),
                                                                  rel=1e-12)
    # tsiolkovsky(dv, Isp, m_dry) is propellant from the final mass
    from c2o_dvbud.rocket import propellant_for_dv_final
    assert sp.tsiolkovsky(34.32, 208.0, 12.0) == pytest.approx(propellant_for_dv_final(12.0, 34.32, 208.0),
                                                               rel=1e-12)
    # drag make-up: same formula, SpaceCDF's own density (100 x low at 500 km, VALIDATION section 4)
    h = 513.0
    rho_scdf = 6.57e-15 * math.exp(-(h - 500.0) / 54.0)
    r = re_ + h * 1e3
    a_m = 0.01
    ours = M.drag_makeup_per_year(rho_scdf, r, 1.0 / (2.2 * a_m), mu)
    assert so.delta_v_station_keeping(h, 1.0, 2.2, a_m) == pytest.approx(ours, rel=1e-9)
    assert L.Exponential(1.0).rho(500e3) / 6.57e-15 > 90
    # disposal lifetime: SpaceCDF's routine and the tool's integrator on SpaceCDF's density
    d = spacecdf.disposal_module()
    life_s = d.decay_lifetime_years(550.0, 2030.5, 4.0, 0.03, "nominal")
    life_t = L.lifetime_circular(550e3, 4.0 / (2.2 * 0.03), L.SpaceCDFMsis(scenario="nominal"), 2030.5,
                                 stop_alt=150e3).years
    assert life_t == pytest.approx(life_s, rel=5e-3)


def test_examples_exist():
    assert {p.name for p in EXAMPLES.glob("*.yaml")} >= {"eosat1_budget.yaml", "s5_former_monoprop_budget.yaml",
                                                         "s5_former_monoprop_blowdown.yaml",
                                                         "eosat1_disposal.yaml", "eosat1_natural_decay.yaml"}
