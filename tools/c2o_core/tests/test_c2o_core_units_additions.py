"""Units added 2026-12-04 (tool builders' requests)."""
import math

import pytest

from c2o_core import units as u


@pytest.mark.parametrize("text,dim,si", [
    ("540 J/K", "heat_capacity", 540.0),
    ("167 W/m/K", "thermal_conductivity", 167.0),
    ("167 W/(m K)", "thermal_conductivity", 167.0),
    ("2.7 g/cm3", "density", 2700.0),
    ("23.6e-6 1/K", "per_temperature", 23.6e-6),
    ("23.6 ppm/K", "expansion", 23.6e-6),          # alias used by struct
    ("-0.002 1/K", "temperature_coefficient", -0.002),
    ("5500 rpm", "angular_rate", 5500 * 2 * math.pi / 60),
    ("1 T", "magnetic_field", 1.0),
    ("31.2 uT", "magnetic_field", 31.2e-6),
    ("31.2 µT", "magnetic_field", 31.2e-6),
    ("45000 nT", "magnetic_field", 45e-6),
    ("2 mT", "magnetic_field", 2e-3),
    ("3 uN m", "torque", 3e-6),
    ("0.002 1/s", "rate", 0.002),
    ("70 GPa", "pressure", 70e9),
    ("12 kN", "force", 12e3),
    ("5e4 N/m", "stiffness", 5e4),
    ("3 kN/mm", "stiffness", 3e6),
    ("2 N/mm", "stiffness", 2e3),
    ("14 N m^2", "flexural_rigidity", 14.0),
    ("14 N m2", "flexural_rigidity", 14.0),
    ("2.5e4 mm^4", "second_moment", 2.5e-8),
    ("2.5e4 mm4", "second_moment", 2.5e-8),
    ("1.6 kg/m^2", "areal_density", 1.6),
    ("1.6 kg/m2", "mass_per_area", 1.6),
    ("0.2 kg/m", "linear_density", 0.2),
    ("2 K/min", "temperature_rate", 2 / 60),
    ("4 MiB", "data", 4 * 8 * 2 ** 20),
    ("4 MB", "data", 32e6),
])
def test_c2o_core_new_units(text, dim, si):
    assert u.parse(text, dim) == pytest.approx(si, rel=1e-12)


def test_c2o_core_temperature_difference():
    assert u.parse("10 K", "temperature_difference") == 10.0
    with pytest.raises(u.UnitError):          # degC is an offset unit
        u.parse("10 degC", "temperature_difference")
    with pytest.raises(u.UnitError):
        u.parse("10 K/min", "temperature_difference")


def test_c2o_core_new_units_refuse_wrong_dimension():
    with pytest.raises(u.UnitError):
        u.parse("31 uT", "torque")
    with pytest.raises(u.UnitError):
        u.parse("5 N m", "flexural_rigidity")   # torque is not N m^2
    with pytest.raises(u.UnitError):
        u.parse("0.1 1/s", "frequency")         # a rate is not Hz on purpose


def test_c2o_core_round_trip_and_si_unit():
    for unit in ("uT", "rpm", "g/cm3", "kN/mm", "mm^4", "MiB", "W/m/K", "uN m"):
        assert u.to(u.convert(3.7, unit), unit) == pytest.approx(3.7, rel=1e-12)
    assert u.si_unit("magnetic_field") == "T"
    assert u.si_unit("expansion") == "1/K"
    assert u.dimension_of("rpm") == "angular_rate"
    assert "uT" in u.known_units("magnetic_flux_density")
