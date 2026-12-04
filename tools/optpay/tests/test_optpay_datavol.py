"""Data rate and volume identities."""
import pytest

from c2o_optpay import datavol as dv


def test_frame_equals_rate_times_time():
    raw = dv.raw_rate(8192, 4, 12, 244.0)
    assert dv.frame_bits(8192, 4, 12, 2048) == pytest.approx(raw * 2048 / 244.0)
    assert dv.readout_time(dv.frame_bits(8192, 4, 12, 2048), raw) == pytest.approx(2048 / 244.0)


def test_downlink_round_trip_and_capacity():
    v = 4 * 2 ** 20 * 8
    t = dv.downlink_time(v, 128000.0, 0.8)
    assert t * 128000.0 * 0.8 == pytest.approx(v)
    assert t == pytest.approx(327.68)                                       # O1 Ch. 8
    assert dv.daily_capacity(5.6 * 3600, 128000.0, 0.8) / 8e6 == pytest.approx(258.048)   # P1 ch11 E


def test_compression_store_and_fill():
    f = dv.frame_bits(8192, 4, 12, 2048)
    assert dv.compressed(f, 2.0) == pytest.approx(f / 2)
    assert dv.items_in_store(20000 * 8e6, f) == pytest.approx(198.6821492513021)   # P1 ch11 B
    assert dv.days_to_fill(20000 * 8e6, 15.24 * f) == pytest.approx(13.037, abs=1e-3)   # P1 ch11 P7
    assert dv.days_to_fill(1.0, 1.0, 2.0) == float("inf")
    with pytest.raises(ValueError):
        dv.compressed(f, 0.0)
