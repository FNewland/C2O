"""Worst-case torques: closed forms, vector forms, EOSAT-1 (books/S4 H3) and SpaceCDF Phase A."""
import math
import re

import numpy as np
import pytest

from adcsbud_helpers import I_CFG, R_513
from c2o_adcsbud import env, torques as T

MU = env.MU


def test_gravity_gradient_closed_form_equals_vector_search():
    closed = T.gravity_gradient_max(R_513, I_CFG)
    assert closed == pytest.approx(2.198e-7, abs=5e-11)                    # books/S4 H3
    assert T.gravity_gradient_search(R_513, I_CFG) == pytest.approx(closed, rel=1e-4)


def test_gravity_gradient_factor_half():
    """TOOL_MAP T8 and the aocs.yaml comment write 3 mu/r^3 dI; the torque is half that."""
    dI = 0.12
    full = 3 * MU / R_513 ** 3 * dI
    assert T.gravity_gradient(R_513, dI) == pytest.approx(full / 2)
    # vector form for a diagonal body tilted 45 deg about Y in the x-z plane
    I = np.diag([0.18, 0.15, 0.06])
    n = np.array([math.sin(math.pi / 4), 0, math.cos(math.pi / 4)])
    assert np.linalg.norm(T.gravity_gradient_vector(n, I, R_513)) == pytest.approx(full / 2, rel=1e-12)


def test_gravity_gradient_zero_on_principal_axis():
    I = np.diag([0.18, 0.15, 0.06])
    assert np.linalg.norm(T.gravity_gradient_vector([0, 0, 1], I, R_513)) == 0.0


def test_aero_srp_magnetic_closed_forms():
    v = math.sqrt(MU / R_513)
    assert T.aero_torque(2e-12, v, 2.2, 0.06, 0.03) == pytest.approx(2.291e-7, abs=5e-11)
    assert T.srp_torque(0.34, 0.05, cr=1.5) == pytest.approx(1.158e-7, abs=5e-11)
    assert T.srp_torque(0.34, 0.05, q=0.5) == T.srp_torque(0.34, 0.05, cr=1.5)
    assert T.srp_torque(1.0, 1.0, q=0.0, incidence_rad=math.pi / 3) == pytest.approx(0.5 * 1361 / 299792458)
    with pytest.raises(ValueError):
        T.srp_torque(1.0, 1.0)
    b = env.dipole_field(R_513, math.pi / 2, 3.12e-5)
    assert b == pytest.approx(49.5e-6, abs=0.05e-6)                            # H3 polar field
    m = [0.008, -0.005, 0.006]
    assert T.magnetic_torque(m, b) == pytest.approx(5.532e-7, abs=5e-11)
    # vector route: D perpendicular to B gives |D||B|
    assert np.linalg.norm(T.magnetic_torque_vector([0, 0, 0.1], [3e-5, 0, 0])) == pytest.approx(3e-6)


def test_worst_case_set_books_s4_h3():
    b = env.dipole_field_range(R_513, 3.12e-5)[1]
    wc = T.worst_case(R_513, I_CFG, 2e-12, 2.2, 0.06, 0.03, 0.34, 0.05, 1.5, [0.008, -0.005, 0.006], b)
    assert wc.total == pytest.approx(1.118e-6, abs=5e-10)
    assert wc.rss == pytest.approx(6.482e-7, abs=5e-11)
    assert wc.dominant == "magnetic"


def test_thrust_misalignment_books_s4_ch04():
    assert T.thrust_misalignment(0.33, 0.005) == pytest.approx(1.65e-3)
    H = T.thrust_angular_impulse(12.255, 5.72, 0.005)
    assert H == pytest.approx(0.350, abs=0.0005)                                 # 350 mN m s
    assert T.max_offset_for_momentum(0.7 * 0.0733619, 12.255, 5.72) == pytest.approx(0.73e-3, abs=0.005e-3)


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF compute_disturbance_torques (Phase A) equals the tool at its own inputs (TOOL_MAP section 0)."""
    import sys
    sys.path.insert(0, str(repo / "design/packages/spacecdf-common/src"))
    try:
        from spacecdf_common.physics.aocs import compute_disturbance_torques
    except ImportError as exc:  # pragma: no cover
        pytest.skip(f"spacecdf_common not importable: {exc}")
    h, m, A, L, D, d, ratio = 500.0, 12.0, 0.06, 0.366, 0.0112, 0.03, 0.1
    s = compute_disturbance_torques(h, m, A, L, D, d, ratio)
    re_ = 6378.137e3                  # SpaceCDF's one Earth radius since December 2026 (physics/constants.py)
    a = re_ + h * 1e3
    dI = m * L ** 2 * ratio / 12
    assert T.gravity_gradient(a, dI) == pytest.approx(s["gravity_gradient"], rel=1e-12)
    assert T.srp_torque(A, d, q=0.5) == pytest.approx(s["solar_pressure"], rel=1e-6)
    assert T.magnetic_torque(D, env.dipole_field(a, 0.0, 3e-5, re_)) == pytest.approx(s["magnetic"], rel=1e-12)
    rho = 1.95e-13 * math.exp(-(h - 400) / 53.3)          # SpaceCDF's own density model at 500 km
    assert T.aero_torque(rho, math.sqrt(MU / a), 2.2, A, d) == pytest.approx(s["aerodynamic"], rel=1e-12)


def test_no_gpl_imports():
    from adcsbud_helpers import PKG
    for path in (PKG / "src" / "c2o_adcsbud").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
