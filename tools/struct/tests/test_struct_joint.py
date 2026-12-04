"""Bolted joints (S1 Ch. 7, NUMBERS N7; NASA TM-106943 Table I)."""
import math

import pytest

from struct_testutil import book_out, examples  # noqa: F401
from c2o_struct import joint as J


def test_thread_geometry():
    m3 = J.thread(3e-3, 0.5e-3)
    assert m3["As"] * 1e6 == pytest.approx(5.03, abs=0.005)       # ISO 898-1 stress area of M3: 5.03 mm2
    assert (m3["d2"] * 1e3, m3["d3"] * 1e3) == pytest.approx((2.675, 2.387), abs=5e-4)
    assert J.thread(2.5e-3, 0.45e-3)["As"] * 1e6 == pytest.approx(3.39, abs=0.005)        # N7.2
    assert J.thread(5e-3, 0.8e-3)["As"] * 1e6 == pytest.approx(14.2, abs=0.05)           # ISO M5: 14.2 mm2


@pytest.mark.parametrize("tkd,pmin,pmax", [(204, 146, 256), (334, 239, 417), (502, 359, 628), (774, 553, 967),
                                           (1105, 789, 1381), (2011, 1436, 2514), (8835, 6311, 11043)])
def test_chambers_table_i(tkd, pmin, pmax):
    """Every printed row of NASA TM-106943 Table I (u = 25 %, 5 % relaxation of the minimum)."""
    pre = J.preload_from_nominal(tkd, 0.25, 0.05, relaxation_model="chambers")
    assert pre.P_min_sep == pytest.approx(pmin, abs=1.0)
    assert pre.P_max == pytest.approx(pmax, abs=1.5)      # the table rounds T/KD before multiplying


def test_preload_and_stiffness_s1():
    pre = J.preload(1.2, 0.20, 3e-3, 0.35, 0.05, 4)
    assert (pre.P_nom, pre.P_max, pre.P_min_sep, pre.P_min_slip) == pytest.approx((2000, 2700, 1235, 1567.5))  # N7.4
    th = J.thread(3e-3, 0.5e-3)
    kb, L = J.bolt_stiffness(201e9, th["As"], 4.5e-3, 3e-3)
    kc = J.cone_stiffness(68.9e9, 4.5e-3, 5.5e-3, 3.4e-3, 30)
    assert (L * 1e3, kb / 1e6, kc / 1e6) == pytest.approx((6.9, 146.6, 540.9), abs=0.05)     # N7.7
    assert kb / (kb + kc) == pytest.approx(0.213, abs=5e-4)
    # independent route for the cone: integrate the frustum compliance numerically
    import numpy as np
    z = np.linspace(0, 4.5e-3, 200001)
    D = 5.5e-3 + 2 * z * math.tan(math.radians(30))
    A = math.pi / 4 * (D ** 2 - 3.4e-3 ** 2)
    assert 1 / np.trapezoid(1 / (68.9e9 * A), z) == pytest.approx(kc, rel=1e-6)


def test_thermal_change_two_routes():
    th = J.thread(3e-3, 0.5e-3)
    kb, _ = J.bolt_stiffness(201e9, th["As"], 4.5e-3, 3e-3)
    kc = J.cone_stiffness(68.9e9, 4.5e-3, 5.5e-3, 3.4e-3)
    layers = [(4.0e-3, 23.6e-6), (0.5e-3, 16.5e-6)]
    dP = J.thermal_preload_change(16.5e-6, layers, 40.0, kb, kc)
    assert dP == pytest.approx(131.0, abs=0.05)                                             # N7.5
    # second route: compatibility. Free mismatch delta shared by bolt and members in series
    delta = (4e-3 * 23.6e-6 + 0.5e-3 * 16.5e-6 - 4.5e-3 * 16.5e-6) * 40.0
    x = delta * kc / (kb + kc)          # bolt stretch
    assert kb * x == pytest.approx(dP, rel=1e-12)
    ti = J.thermal_preload_change(16.5e-6, [(4.0e-3, 23.6e-6), (0.5e-3, 8.6e-6)], 40.0, kb, kc)
    assert ti == pytest.approx(112.8, abs=0.05)                                             # N7.21


def test_joint_case_branches():
    pre = J.preload_from_nominal(2000.0, 0.35, 0.05)
    small = J.joint_case("a", 100.0, 0.0, pre, 0.2, 0.5, 1.98, 1.98, 2.25, 5534, 4427, 2952, 0.1)
    assert not small.separated_at_ultimate
    assert small.bolt_load_ultimate == pytest.approx(2700 + 0.1 * 2.25 * 100)
    big = J.joint_case("b", 2000.0, 0.0, pre, 0.2, 0.5, 1.98, 1.98, 2.25, 5534, 4427, 2952, 0.1)
    assert big.separated_at_ultimate and big.bolt_load_ultimate == pytest.approx(2.25 * 2000)
    assert big.mos_separation < 0
    assert small.T_separation == pytest.approx(1235 / 0.9)                                   # P7.2 form 1/(1 - n phi)


def test_eosat1_joint_example(examples, book_out):
    r = examples("eosat1_joint_imager_m3.yaml")
    d = r.data
    c = d["cases"]
    assert [round(x, 1) for x in (c["axial"]["T"], c["lateral"]["T"], c["lateral"]["V"])] == [111.1, 279.3, 111.1]  # N7.9
    assert (round(c["axial"]["mos_separation"], 2), round(c["axial"]["mos_tension_ultimate"], 2),
            round(c["axial"]["mos_yield"], 2)) == (4.62, 0.94, 0.55)                       # N7.11
    L = c["lateral"]
    assert (round(L["mos_separation"], 2), round(L["mos_slip"], 2), round(L["mos_tension_ultimate"], 2),
            round(L["mos_yield"], 2), round(L["mos_interaction"], 2)) == (1.23, -0.57, 0.91, 0.53, 0.89)  # N7.12
    assert round(d["P_min_sep_N"]) == 1104 and round(d["P_max_N"]) == 2831                    # N7.6
    assert round(d["tightening"]["sigma_vm"] / 1e6) == 739 and round(d["thread_strip"]["strip_parent_N"]) == 6902
    assert not r.passed                       # slip fails on purpose: S1 adds dowel pins (N7.19)
    b7 = book_out("ch07_joints")["WE7.1"]
    for k in ("mos_separation", "mos_slip", "mos_tension_ultimate", "mos_yield", "mos_interaction"):
        book = {"mos_separation": "MoS_separation", "mos_slip": "MoS_slip", "mos_tension_ultimate": "MoS_tension_ult",
                "mos_yield": "MoS_yield", "mos_interaction": "MoS_interaction"}[k]
        assert L[k] == pytest.approx(b7["cases"]["lateral"][book], rel=1e-5)
    assert d["phi"] == pytest.approx(b7["phi"], rel=1e-12)
