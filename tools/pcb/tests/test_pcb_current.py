"""Trace current capacity: IPC-2221 and Brooks-Adam, inverses checked by root finding."""
import pytest

from pcb_testutil import MIL
from c2o_pcb import current as I
from c2o_pcb.qty import OZ_THICKNESS_M as OZ


@pytest.mark.parametrize("cur,oz,dt,internal", [(1.0, 1, 10, False), (3.21, 2, 10, False), (0.5, 0.5, 20, True),
                                                (10, 3, 30, True)])
def test_inverses_against_root_finding(cur, oz, dt, internal):
    w = I.ipc2221_width(cur, oz * OZ, dt, internal)
    assert I.ipc2221_current(w, oz * OZ, dt, internal) == pytest.approx(cur, rel=1e-12)
    env = "internal" if internal else "external"
    assert w == pytest.approx(I.width_numeric(cur, oz * OZ, dt, "ipc2221", env), rel=1e-9)
    for e in ("external", "internal", "vacuum"):
        wb, _ = I.brooks_adam_width(cur, oz * OZ, dt, e)
        assert I.brooks_adam_dt(cur, wb, oz * OZ, e)[0] == pytest.approx(dt, rel=1e-9)
        assert wb == pytest.approx(I.width_numeric(cur, oz * OZ, dt, "ba", e), rel=1e-7)


def test_ipc2221_advanced_circuits_form():
    # Width = Area / (1.378 mil/oz x oz): 1 A, 1 oz, 10 K external -> 16.3 mil^2 / 1.378 = 11.8 mil
    w = I.ipc2221_width_oz(1.0, 1.0, 10.0)
    area = (1.0 / (0.048 * 10 ** 0.44)) ** (1 / 0.725)
    assert w / MIL == pytest.approx(area / 1.378, rel=1e-12)
    assert w / MIL == pytest.approx(11.8, abs=0.05)


def test_brooks_adam_structure():
    t = 2 * OZ
    a1, r = I.brooks_adam_dt(1.0, 50 * MIL, t, "external")
    a2, _ = I.brooks_adam_dt(2.0, 50 * MIL, t, "external")
    assert a2 / a1 == pytest.approx(2 ** r.a)
    # in vacuum a trace runs hotter than the same trace in air (0.5-2 oz). The 3 oz fits cross:
    # the vacuum row (status C) gives about the external-air value, within 5 %
    for w in (10, 50, 200):
        air = I.brooks_adam_dt(2.0, w * MIL, 3 * OZ, "external")[0]
        assert I.brooks_adam_dt(2.0, w * MIL, 3 * OZ, "vacuum")[0] == pytest.approx(air, rel=0.05)
    for oz in (0.5, 1, 2):
        for w in (10, 50, 200):
            air = I.brooks_adam_dt(2.0, w * MIL, oz * OZ, "external")[0]
            vac = I.brooks_adam_dt(2.0, w * MIL, oz * OZ, "vacuum")[0]
            assert vac > air
    # 1 oz in vacuum has no row: bracketed by 0.5 and 2 oz, the hotter kept and flagged
    _, row = I.brooks_adam_dt(1.0, 20 * MIL, 1 * OZ, "vacuum")
    assert row.status == "C" and "[TO CONFIRM]" in row.cite()


def test_required_width_takes_the_larger():
    r = I.required_width(3.07, 2 * OZ, 10, "external", "vacuum")
    assert r.width_m == max(r.width_ipc2221_m, r.width_brooks_adam_m)
    assert r.governing == "brooks_adam"
    with pytest.raises(ValueError):
        I.required_width(1, OZ, 10, "middle")
