"""Small wrappers that the benchmark files (``benchmarks/*.yaml``) call by name.

Each takes plain inputs (SI after ``input_dims`` parsing) and returns one number, so that
``c2o_core.bench`` can run it. They call the same functions the case files use.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

from . import derate as D
from . import fmeca as F
from . import fta as FT
from . import life as L
from . import partscount as PC
from . import rbd as RB

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"


# ------------------------------------------------------------------ RBD and life
def kofn(r: float, k: int, n: int) -> float:
    return RB.R(RB.build({"name": "g", "type": "k_of_n", "k": k, "n": n, "R": r}), 0.0)


def series_identical(r: float, n: int) -> float:
    return RB.R(RB.build({"name": "g", "type": "series", "n": n, "R": r}), 0.0)


def standby(fit: float, t: float, n: int = 2, d: float = 0.0, c: float = 1.0) -> float:
    """Markov-chain standby group as the tool evaluates it for any n."""
    return L.r_standby_markov(L.fit_to_lambda(fit), t, int(n), d, c)


def hot_pair_beta_unreliability(fit: float, t: float, beta: float) -> float:
    b = RB.build({"name": "pair", "type": "parallel", "n": 2, "fit": fit, "beta": beta})
    return 1.0 - RB.R(b, t)


def weibull_median(beta: float, eta: float) -> float:
    return L.weibull_median(beta, eta)


def weibull_R(t: float, beta: float, eta: float) -> float:
    return RB.R(RB.build({"name": "u", "weibull": {"beta": beta, "eta": f"{eta} s"}}), t)


def series_birnbaum(r: list[float], index: int = 0) -> float:
    root = RB.build({"name": "s", "type": "series",
                     "blocks": [{"name": f"b{i}", "R": x} for i, x in enumerate(r)]})
    return RB.importance(root, 0.0)[index]["birnbaum"]


def uncertainty_quantile(fit: float, t: float, ef: float, q: float, n: int = 20000, seed: int = 20261201) -> float:
    """Quantile of R(t) of one exponential unit under a lognormal rate with error factor ef."""
    b = RB.build({"name": "u", "fit": fit, "ef": ef})
    return RB.uncertainty(b, t, n, seed, quantiles=(q,))["quantiles"][f"{q:g}"]


# ------------------------------------------------------------------ fault trees
def _vote_tree(q: float, k: int, m: int) -> FT.FaultTree:
    ev = {f"E{i + 1}": q for i in range(m)}
    return FT.FaultTree({"TOP": FT.Gate("vote", list(ev), k)}, ev)


def vote_cut_sets(q: float, k: int, m: int) -> int:
    return len(FT.cut_sets(_vote_tree(q, k, m)))


def vote_exact(q: float, k: int, m: int) -> float:
    return FT.top_exact(_vote_tree(q, k, m))


def _pressure_tank() -> FT.FaultTree:
    """NASA Fault Tree Handbook (2002) section 10.2 pressure tank, rebuilt from its five
    published minimal cut sets {K2}, {T}, {S, S1}, {S, K1}, {S, R} and Table 10-1."""
    q = {"T": 5e-6, "K2": 3e-5, "S": 1e-4, "K1": 3e-5, "R": 1e-4, "S1": 3e-5}
    gates = {"TOP": FT.Gate("or", ["K2", "T", "G1"]), "G1": FT.Gate("and", ["S", "G2"]),
             "G2": FT.Gate("or", ["S1", "K1", "R"])}
    return FT.FaultTree(gates, q)


def pressure_tank(quantity: str) -> float:
    t = _pressure_tank()
    a = FT.analyse(t)
    if quantity == "n_cut_sets":
        return len(a["cut_sets"])
    if quantity == "rare_event":
        return a["rare_event"]
    if quantity.startswith("fv_rare:"):
        e = quantity.split(":", 1)[1]
        cs = a["cut_sets"]
        return sum(math.prod(t.q[x] for x in c) for c in cs if e in c) / a["rare_event"]
    raise ValueError(quantity)


# ------------------------------------------------------------------ FMECA
HAND_ROWS = [((1, 1), True), ((2, 2), True), ((3, 2), False), ((3, 3), True), ((4, 4), False), ((2, 1), False)]


def fmeca_hand_rows() -> int:
    """Rows of D4 Appendix C case C-FMECA-1 (severity, PN) -> critical, scored by the tool."""
    rows = [{"id": f"R{i}", "item": "x", "mode": "y", "severity": s, "probability": {"level": pn}}
            for i, ((s, pn), _) in enumerate(HAND_ROWS)]
    scored = F.score_rows(rows, 1.0)
    return sum(r.critical == want for r, (_, want) in zip(scored, HAND_ROWS))


def fmeca_pn(p: float) -> int:
    return F.pn_of(p)


# ------------------------------------------------------------------ parts count
def partscount_fit(rows: list[dict]) -> float:
    return L.lambda_to_fit(PC.total_lambda(PC.parse_rows(rows)))


# ------------------------------------------------------------------ derating
def allowed_applied(standard: str, family: str, parameter: str, rated: float, temp_c: float | None = None) -> float:
    t = D.load_table(standard)
    return D.allowed_ratio(t.rule(family, parameter), temp_c) * rated


def allowed_ratio(standard: str, family: str, parameter: str, temp_c: float | None = None) -> float:
    t = D.load_table(standard)
    return D.allowed_ratio(t.rule(family, parameter), temp_c)


def supply_over(bus_max: float, input_max: float) -> float:
    """Volts by which a bus maximum exceeds a unit's input maximum (through the supply case)."""
    import tempfile
    from pathlib import Path
    from .cases import run_case
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "c.yaml"
        p.write_text(f'schema: c2o.dependability.supply/1\nbus: {{min: "0 V", max: "{bus_max} V"}}\n'
                     f'units: [{{name: u, input: {{min: "0 V", max: "{input_max} V"}}}}]\n', encoding="utf-8")
        return float(run_case(p).data["numbers"]["over:u"])


# ------------------------------------------------------------------ EOSAT-1 example cases
@lru_cache(maxsize=None)
def _case(name: str):
    from .cases import run_case
    return run_case(EXAMPLES / name)


def case_number(case: str, key: str) -> float:
    """A number from an EOSAT-1 example case (needs the C2O checkout for the configs)."""
    return float(_case(case).data["numbers"][key])
