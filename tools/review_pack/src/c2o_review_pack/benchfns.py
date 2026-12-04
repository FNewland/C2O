"""Functions the benchmark files call (``method: c2o_review_pack.benchfns:<name>``).

Each returns one float so that ``c2o_core.bench`` can compare it with the published value.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from . import evm as _evm
from . import items as _items
from . import risks as _risks

PKG = Path(__file__).resolve().parents[2]
EXAMPLES = PKG / "examples" / "eosat1"
RANK = {"very low": 1, "low": 2, "medium": 3, "high": 4, "very high": 5}
D1_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}


# ------------------------------------------------------------------ EVM
def evm_indicator(bac: float, pv: float, ev: float, ac: float, name: str, eac: float | None = None) -> float:
    return float(_evm.indicators(bac, pv, ev, ac, eac)[name])


def earned_schedule_table(pv: list, ev: float) -> float:
    """ES from a cumulative PV list at periods 0, 1, 2, ... (PV at period 0 is 0)."""
    return _evm.earned_schedule(list(enumerate([0.0] + [float(x) for x in pv])), ev)


@lru_cache(maxsize=1)
def _eosat1_evm() -> dict:
    return _evm.evaluate(_evm.load_evm(EXAMPLES / "evm_month15.yaml"))


def eosat1_evm(name: str) -> float:
    e = _eosat1_evm()
    if name in e["indicators"]:
        return float(e["indicators"][name])
    if name in e.get("earned_schedule", {}):
        return float(e["earned_schedule"][name])
    return float(e[name])


# ------------------------------------------------------------------ risk index
def ecss_index_rank(likelihood: int, severity: int) -> float:
    """Rank (1 very low ... 5 very high) of a cell of the ECSS-M-ST-80C Figure 5-5 example index."""
    sc = _risks.load_scheme("ecss_m_st_80c_example")
    return float(RANK[sc.band(int(likelihood), int(severity))])


def ecss_unacceptable_cells() -> float:
    sc = _risks.load_scheme("ecss_m_st_80c_example")
    return float(sum(1 for lk in range(1, 6) for c in range(1, 6) if not sc.acceptable(sc.band(lk, c))))


def d1_band_rank(likelihood: int, consequence: int) -> float:
    """Rank (1 low ... 4 critical) of a cell under D1's 5 x 5 bands."""
    return float(D1_RANK[_risks.load_scheme("d1_5x5").band(int(likelihood), int(consequence))])


def eosat1_risk_sum(review: str) -> float:
    reg = _risks.load_register(EXAMPLES / "risks_x09.yaml")
    return float(_risks.assess(reg, review)["sum_of_scores"])


# ------------------------------------------------------------------ RID closure
def rid_expected_open(n_minor: int, tau_minor: float, n_major: int, tau_major: float, t: float) -> float:
    return _items.expected_open(t, [(int(n_minor), tau_minor), (int(n_major), tau_major)])


def rid_t90(n_minor: int, tau_minor: float, n_major: int, tau_major: float) -> float:
    return _items.time_to_close(0.9, [(int(n_minor), tau_minor), (int(n_major), tau_major)])


# ------------------------------------------------------------------ EOSAT-1 packs (consistency)
@lru_cache(maxsize=4)
def _pack(name: str):
    from .pack import build
    return build(EXAMPLES / name)


def eosat1_pdr_margin(budget: str, policy: str, field: str) -> float:
    pk = _pack("pdr/pack_pdr.yaml")
    row = next(r for r in pk.sections["margins"] if r["budget"] == budget and r["policy"] == policy)
    return float(row[field])


def eosat1_ar_vcd(field: str) -> float:
    v = _pack("ar/pack_ar.yaml").sections["vcd"]
    x = v[field]
    return float(len(x) if isinstance(x, list) else x)
