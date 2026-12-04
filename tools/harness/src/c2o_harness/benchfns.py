"""Functions called by the benchmark files (``benchmarks/*.yaml``, schema ``c2o.benchmark/1``).

Each takes plain keyword inputs and returns one float in the unit the benchmark states.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from . import wire

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"


def resistance_ohm_per_km(awg: int, temp_c: float, rho20: float | None = None,
                          rounded: bool = True) -> float:
    kw = {} if rho20 is None else {"rho20": rho20}
    return wire.resistance_per_m(int(awg), temp_c + 273.15, rounded=rounded, **kw) * 1e3


def copper_kg_per_km(awg: int, rounded: bool = True) -> float:
    return wire.conductor_mass_per_m(int(awg), rounded=rounded) * 1e3


def ecss_single_wire(awg: int, t_env_c: float, t_wire_c: float, metal: str = "copper") -> float:
    return wire.ecss_annex_c_current(int(awg), t_env_c + 273.15, t_wire_c + 273.15, metal)


def msfc_derated(awg: int, n: int, rating_c: float) -> float:
    return wire.derated_current(int(awg), int(n), "msfc", float(rating_c)).current_A


def pair_drop_mV(awg: int, length_m: float, current_a: float, temp_c: float = 20.0,
                 rho20: float | None = None, rounded: bool = True) -> float:
    """Round-trip drop of a supply/return pair of one-way length ``length_m``."""
    return 2 * length_m * resistance_ohm_per_km(awg, temp_c, rho20, rounded) * 1e-3 * current_a * 1e3


@lru_cache(maxsize=None)
def _lines(name: str) -> dict:
    from .cases import flatten, run_lines
    return flatten(run_lines(EXAMPLES / name))


def s3_we10_2(quantity: str) -> float:
    """A number of books/S3 Worked example 10.2 from ``examples/eosat1/s3_we10_2_drop.yaml``."""
    return float(_lines("s3_we10_2_drop.yaml")[quantity])


def d4_table_13_4(quantity: str) -> float:
    """A number of books/D4 Table 13.4 from ``examples/eosat1/d4_pdm_bundle.yaml``."""
    return float(_lines("d4_pdm_bundle.yaml")[quantity])
