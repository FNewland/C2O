import math

import pytest

from c2o_core import units as u


def test_parse_basic():
    assert u.parse("513 km", "length") == 513000.0
    assert u.parse("97.39 deg", "angle") == pytest.approx(math.radians(97.39))
    assert u.parse("-15 degC", "temperature") == pytest.approx(258.15)
    assert u.parse("100 Wh", "energy") == 360000.0
    assert u.parse("22 bar", "pressure") == 22e5
    assert u.parse("2200 MHz", "frequency") == 2.2e9
    assert u.parse("5.5 um", "length") == pytest.approx(5.5e-6)
    assert u.parse("1.5e3 m", "length") == 1500.0
    assert u.parse(42.0, "length") == 42.0          # bare number is SI


def test_parse_refuses():
    with pytest.raises(u.UnitError):
        u.parse("6.8 grms", "acceleration")          # g refused (TOOL_MAP principle 5)
    with pytest.raises(u.UnitError):
        u.parse("3 g", "acceleration")
    with pytest.raises(u.UnitError):
        u.parse("513 km", "mass")                    # wrong dimension
    with pytest.raises(u.UnitError):
        u.parse("513", "length")                     # unit required
    with pytest.raises(u.UnitError):
        u.parse("5 furlong", "length")


def test_to_and_roundtrip():
    assert u.to(258.15, "degC") == pytest.approx(-15.0)
    assert u.to(513000.0, "km") == 513.0
    assert u.to(9.80665 * 6.8, "g") == pytest.approx(6.8)   # display in g allowed
    for unit, dim in [("km", "length"), ("deg", "angle"), ("degC", "temperature"),
                      ("Wh", "energy"), ("bar", "pressure"), ("deg/day", "angular_rate")]:
        assert u.to(u.parse(f"12.5 {unit}", dim), unit) == pytest.approx(12.5)


def test_db():
    assert u.db(2.0) == pytest.approx(3.0103, abs=1e-4)
    assert u.undb(u.db(123.4)) == pytest.approx(123.4)
    assert u.dbw(2.0) == pytest.approx(3.0103, abs=1e-4)
    assert u.dbm(1.0) == pytest.approx(30.0)
    with pytest.raises(ValueError):
        u.db(0.0)


def test_g0_exact():
    assert u.g0 == 9.80665
