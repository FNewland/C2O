import pytest

from c2o_fpga_flow.qty import QuantityError, parse_flux, parse_q, parse_rate, to_fit


def test_rates():
    assert parse_rate("1.25e-9 /day") == pytest.approx(1.25e-9 / 86400)
    assert parse_rate("1.5e-4 /s") == 1.5e-4
    assert parse_rate("1.5e-4 1/s") == 1.5e-4
    assert parse_rate("2 /yr") == pytest.approx(2 / (365.25 * 86400))
    assert parse_rate("4.15e-7 /bit/day") == pytest.approx(4.15e-7 / 86400)
    assert to_fit(parse_rate("2000 FIT")) == pytest.approx(2000)
    for bad in (1e-9, "1e-9", "3 /fortnight", True):
        with pytest.raises(QuantityError):
            parse_rate(bad)


def test_flux_and_quantities():
    assert parse_flux("2 /cm2/s") == pytest.approx(2e4)
    assert parse_flux("13 /cm2/h") == pytest.approx(13e4 / 3600)
    with pytest.raises(QuantityError):
        parse_flux(2.0)
    assert parse_q("12 MHz", "frequency", "f") == 12e6
    with pytest.raises(QuantityError):
        parse_q(60, "time", "T")
