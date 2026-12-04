"""Modulation and coding: bit error rate, required Eb/N0, coded symbol rate, occupied bandwidth.

* Uncoded BPSK and Gray-coded QPSK on the AWGN channel: P_b = Q(sqrt(2 Eb/N0)) =
  1/2 erfc(sqrt(Eb/N0)). The required Eb/N0 for a target BER is found by root
  finding. The tests check the closed form against a numerical integral of the
  Gaussian tail.
* Coding gains are not computed here: they come from the case or the EOSAT-1
  configuration, or from the shipped table ``data/ccsds_coding.yaml`` (CCSDS
  130.1-G-3 values, each with its clause).
* Channel symbol rate: R_s = R_b x (n/k)_RS x (frame / data field) x (1/r)_conv
  x (1 + ASM share) / bits per symbol; occupied bandwidth (1 + alpha) R_s for a
  root-raised-cosine filter of roll-off alpha (the S8 and ttc.yaml convention).
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import yaml
from scipy.optimize import brentq
from scipy.special import erfc

DATA = Path(__file__).resolve().parent / "data"
BITS_PER_SYMBOL = {"BPSK": 1, "QPSK": 2, "OQPSK": 2, "8PSK": 3, "GMSK": 1, "FSK": 1}


def ber_bpsk(ebn0_db: float) -> float:
    """Bit error rate of coherent BPSK (and of Gray-coded QPSK per bit) on AWGN."""
    return 0.5 * float(erfc(math.sqrt(10 ** (ebn0_db / 10))))


def ber(ebn0_db: float, modulation: str = "BPSK") -> float:
    m = modulation.upper()
    if m in ("BPSK", "QPSK", "OQPSK"):
        return ber_bpsk(ebn0_db)
    raise ValueError(f"no closed-form BER for {modulation!r} in this tool (BPSK, QPSK, OQPSK)")


def required_ebn0_db(target_ber: float = 1e-5, modulation: str = "BPSK") -> float:
    """Uncoded Eb/N0 (dB) at which the BER equals ``target_ber``."""
    if not 0 < target_ber < 0.5:
        raise ValueError("target BER must be in (0, 0.5)")
    return brentq(lambda x: math.log(max(ber(x, modulation), 1e-300)) - math.log(target_ber), -10.0, 25.0,
                  xtol=1e-12)


@lru_cache(maxsize=1)
def coding_table() -> dict:
    """The shipped CCSDS coding-gain table (checked against data/MANIFEST.yaml)."""
    from .datafiles import verify
    verify("ccsds_coding.yaml")
    doc = yaml.safe_load((DATA / "ccsds_coding.yaml").read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.sclink.coding_table/1":
        raise ValueError("ccsds_coding.yaml: schema must be c2o.sclink.coding_table/1")
    return doc


def coding_gain_db(code: str) -> tuple[float, str]:
    """(gain dB at BER 1e-5 against uncoded BPSK, source clause) for a code id in the table."""
    codes = coding_table()["codes"]
    if code not in codes:
        raise KeyError(f"code {code!r} not in data/ccsds_coding.yaml (have {sorted(codes)})")
    c = codes[code]
    return float(c["gain_db"]), c["source"]


def channel_symbol_rate(rate_bps: float, modulation: str = "BPSK", rs: tuple[int, int] | None = (255, 223),
                        frame: tuple[int, int] | None = (1115, 1107), conv_rate: float | None = 0.5,
                        asm_bytes: int = 0, codeblock_bytes: int | None = None) -> float:
    """Coded channel symbol rate (sym/s).

    ``rs`` = (n, k) of the Reed-Solomon code (None for none); ``frame`` = (frame
    length, data field length) in bytes (None to ignore framing); ``conv_rate``
    = convolutional code rate (None for none); ``asm_bytes`` adds the attached
    sync marker per codeblock of ``codeblock_bytes`` (default: frame x n/k).
    """
    r = float(rate_bps)
    if rs:
        r *= rs[0] / rs[1]
    if frame:
        r *= frame[0] / frame[1]
    if asm_bytes:
        cb = codeblock_bytes or (frame[0] * (rs[0] / rs[1]) if frame and rs else 1115)
        r *= (cb + asm_bytes) / cb
    if conv_rate:
        r /= conv_rate
    return r / BITS_PER_SYMBOL[modulation.upper()]


def occupied_bandwidth_hz(symbol_rate: float, alpha: float = 0.35) -> float:
    """(1 + alpha) R_s, the null-to-null band of a root-raised-cosine spectrum."""
    return (1.0 + alpha) * symbol_rate


def coding_scheme(coding: str) -> dict:
    """Map a ttc.yaml coding name to the expansion parameters."""
    c = (coding or "NONE").upper()
    return {"CONV_RS": {"rs": (255, 223), "conv_rate": 0.5}, "RS": {"rs": (255, 223), "conv_rate": None},
            "CONV": {"rs": None, "conv_rate": 0.5}, "NONE": {"rs": None, "conv_rate": None}}.get(c) or \
        _raise(f"unknown coding {coding!r} (CONV_RS, RS, CONV, NONE)")


def _raise(msg):
    raise ValueError(msg)
