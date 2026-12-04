"""Raw and compressed data rate and volume against storage and downlink.

Data quantities are in bits (``qty`` parses ``"100 MB"`` as 8e8 bit, ``"4 MiB"`` as
4 x 2^20 x 8 bit); rates in bit/s; times in s.

* raw rate = N_px x N_bands x bits x line rate (packed samples, no headers);
* frame = N_px x N_bands x bits x lines;
* downlink time = volume / (rate x efficiency) (efficiency = protocol and planning
  allowance, 0.8 in the O1 planner);
* daily capacity = contact time per day x rate x efficiency;
* a compression ratio is an input (bits in / bits out); the tool does not predict it, so
  every compressed number is labelled an engineering estimate.
"""
from __future__ import annotations

BYTE = 8.0


def raw_rate(n_px: int, n_bands: int, bits: int, line_rate_hz: float) -> float:
    return float(n_px) * n_bands * bits * line_rate_hz


def bits_per_line(n_px: int, n_bands: int, bits: int) -> float:
    return float(n_px) * n_bands * bits


def frame_bits(n_px: int, n_bands: int, bits: int, lines: int | float) -> float:
    return bits_per_line(n_px, n_bands, bits) * lines


def lines_in(volume_bits: float, n_px: int, n_bands: int, bits: int) -> float:
    return volume_bits / bits_per_line(n_px, n_bands, bits)


def readout_time(volume_bits: float, rate_bps: float) -> float:
    return volume_bits / rate_bps


def downlink_time(volume_bits: float, rate_bps: float, efficiency: float = 1.0) -> float:
    return volume_bits / (rate_bps * efficiency)


def daily_capacity(contact_s_per_day: float, rate_bps: float, efficiency: float = 1.0) -> float:
    return contact_s_per_day * rate_bps * efficiency


def compressed(volume_bits: float, ratio: float) -> float:
    if ratio <= 0:
        raise ValueError("compression ratio must be positive")
    return volume_bits / ratio


def items_in_store(store_bits: float, item_bits: float) -> float:
    return store_bits / item_bits


def days_to_fill(store_bits: float, generated_per_day_bits: float, downlinked_per_day_bits: float = 0.0) -> float:
    net = generated_per_day_bits - downlinked_per_day_bits
    return float("inf") if net <= 0 else store_bits / net
