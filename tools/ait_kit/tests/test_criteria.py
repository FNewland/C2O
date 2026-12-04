"""Verify-line grammar."""
import pytest

from c2o_ait_kit import criteria


def test_strict_range_and_compare():
    v = criteria.parse("`eps.bus_voltage` (0x0105) in range [28.4V, 34.0V] within 10s (the console band)")
    assert v.form == "range" and v.param_id == 0x0105 and v.unit == "V"
    assert [(c["condition"], c["value"], c["timeout_s"]) for c in v.checks] == [(">=", 28.4, 10.0), ("<=", 34.0, 10.0)]
    v = criteria.parse("`eps.bat_soc` (0x0101) > 70% within 10s")
    assert v.checks[0]["condition"] == ">" and v.checks[0]["value"] == 70 and v.unit == "%"
    v = criteria.parse("`eps.power_gen` (0x0107) = ~0W within 30s of eclipse entry")
    assert v.approximate and v.checks[0]["condition"] == "==" and "approx" in v.reason


def test_strict_leaves_prose_to_the_operator():
    for text in ("`eps.bat_soc` (0x0101) decreasing at < 1.5% per minute within 60s",
                 "`eps.bus_voltage` (0x0105) > 28.8V (battery sustaining bus) within 10s",
                 "`eps.bus_voltage` (0x0105) returns to [28.8V, 34.0V] within 10s",
                 "Orbit-average power generation > orbit-average power consumption",
                 "TT&C page (ground): `ttc.rssi` (0x0502) > -133 dBm within 30s"):
        assert not criteria.parse(text).convertible, text


def test_lenient_grammar():
    v = criteria.parse("`eps.bus_voltage` (0x0105) > 28.8V (battery sustaining bus) within 10s", "lenient")
    assert v.checks[0]["value"] == 28.8
    v = criteria.parse("`eps.bus_voltage` (0x0105) returns to [28.8V, 34.0V] within 10s", "lenient")
    assert len(v.checks) == 2
    assert not criteria.parse("`eps.bat_soc` (0x0101) increasing within 120s", "lenient").convertible


def test_approximate_with_tolerance_and_predicate_form():
    v = criteria.parse("`eps.power_gen` (0x0107) = ~0W within 30s", approx_tolerance={"eps.power_gen": 1.0})
    assert [(c["condition"], c["value"]) for c in v.checks] == [(">=", -1.0), ("<=", 1.0)]
    v = criteria.parse("`aocs.mode == 3` timeout 60 s")
    assert v.form == "predicate" and v.checks[0]["timeout_s"] == 60.0 and v.checks[0]["value"] == 3
    with pytest.raises(ValueError):
        criteria.parse("x", grammar="loose")


def test_unit_matches():
    assert criteria.unit_matches("V", "V") and criteria.unit_matches("", "W")
    assert criteria.unit_matches("degC", "C") and not criteria.unit_matches("W", "V")
