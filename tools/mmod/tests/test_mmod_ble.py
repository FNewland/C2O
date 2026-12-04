"""Cour-Palais single-wall ballistic limit (NASA JSC-64399 eqs. 4-1 to 4-6)."""


import pytest

from c2o_mmod import ble

TABLE_15_1 = {0.5: (0.132, 0.139), 1.0: (0.254, 0.267), 1.5: (0.374, 0.393), 1.88: (0.463, 0.486),
              2.0: (0.491, 0.516), 2.5: (0.606, 0.637), 3.0: (0.720, 0.757), 4.0: (0.946, 0.995)}


@pytest.mark.parametrize("t_mm", sorted(TABLE_15_1))
def test_d3_table_15_1(t_mm):
    w = ble.Wall.of("al6061-t6", t_mm * 1e-3)
    deb = ble.critical_diameter(w, 2800.0, 10e3, 1.0) * 1e3
    met = ble.critical_diameter(w, 1000.0, 20e3, 1.0) * 1e3
    assert (round(deb, 3), round(met, 3)) == TABLE_15_1[t_mm]


def test_inversion_round_trip_and_scaling():
    w = ble.Wall.of("al6061-t6", 1.5e-3)
    for rho, v, c in [(2800.0, 10e3, 1.0), (1000.0, 20e3, 0.5), (7800.0, 3e3, 0.9)]:
        for mode in ("perforation", "detached_spall", "incipient_spall"):
            dc = ble.critical_diameter(w, rho, v, c, mode)
            assert ble.damage_factor(mode) * ble.penetration_depth(dc, rho, v, c, w) == pytest.approx(1.5e-3, rel=1e-12)
    # d_c scales as t^(18/19) and as (V cos)^(-2/3 * 18/19)
    d1 = ble.critical_diameter(ble.Wall.of("al6061-t6", 1e-3), 2800.0, 10e3)
    d2 = ble.critical_diameter(ble.Wall.of("al6061-t6", 2e-3), 2800.0, 10e3)
    assert d2 / d1 == pytest.approx(2 ** (18 / 19), rel=1e-12)
    d3 = ble.critical_diameter(ble.Wall.of("al6061-t6", 1e-3), 2800.0, 10e3, 0.5)
    assert d3 / d1 == pytest.approx(0.5 ** (-2 / 3 * 18 / 19), rel=1e-12)


def test_density_ratio_branch():
    w = ble.Wall.of("al6061-t6", 1.0)
    # rho_p/rho_t just below and at 1.5 switch the exponent from 1/2 to 2/3
    lo = ble.penetration_depth(0.01, 1.4999 * 2700, 7e3, 1.0, w)
    hi = ble.penetration_depth(0.01, 1.5 * 2700, 7e3, 1.0, w)
    assert hi / lo == pytest.approx(1.5 ** (2 / 3) / 1.4999 ** 0.5, rel=1e-4)


def test_handbook_figure_4_2():
    """JSC-64399 Fig. 4-2: glass (2.5 g/cm3) at 5.9 km/s on Al 1100: t/d 4 attached spall,
    3.4 detached spall, 3 perforated. With BHN 95 (D3) the thresholds are 3.20 / 3.92 / 5.34;
    with Al 1100-H14 properties the equation is conservative (all thresholds above the photographs)."""
    def td(mat, mode):
        return ble.thickness_for(0.01, 2500.0, 5.9e3, 1.0, ble.Wall.of(mat, 1.0), mode) / 0.01
    assert round(td("al6061-t6", "perforation"), 2) == 3.20          # D3 R15.7
    assert 3.4 < td("al6061-t6", "detached_spall") < 4.0
    assert td("al6061-t6", "incipient_spall") > 4.0
    assert td("al1100-h14", "perforation") > 3.4                       # predicts perforation where the test did not
    assert td("al1100-h14", "perforation") == pytest.approx(td("al6061-t6", "perforation") * (95 / 32) ** 0.25
                                                            * (2.70 / 2.71) ** 0.5 * 1, rel=1e-9)


def test_validity_notes():
    assert ble.validity_notes(7e3) == []
    assert "8 km/s" in ble.validity_notes(10e3)[0]
    assert len(ble.validity_notes(5e3, 60.0)) == 1
    with pytest.raises(KeyError):
        ble.damage_factor("melt")
    with pytest.raises(KeyError):
        ble.Wall.of("unobtainium", 1e-3)
