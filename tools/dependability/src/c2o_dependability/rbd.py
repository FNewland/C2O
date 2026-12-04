"""Reliability block diagrams: series, parallel, k-of-n, cold standby, common cause, one-shots.

A diagram is a tree of :class:`Block`. Leaves are units with a life law
(:class:`~c2o_dependability.life.Life`), an optional one-shot success probability (a
deployment, applied once) and an optional duty cycle (a unit switched off part of the time
fails at the dormant ratio while off). Composite blocks:

``series``    all children needed; or ``n`` identical units all needed
``parallel``  any child is enough (hot redundancy)
``k_of_n``    ``k`` of the children (non-identical, exact by dynamic programming), or ``k`` of
              ``n`` identical units, with an optional beta-factor common cause ``beta``
``standby``   one operating unit and ``n - 1`` cold spares, identical and exponential,
              dormant ratio ``d``, switching coverage ``c``, optional ``beta``; closed form for
              ``n = 2`` and an exact Markov chain (matrix exponential) for any ``n``

Identical units in ``k_of_n`` combine the one-shot and the life per unit,
``r1 = p_shot R_life(t)``, then apply the k-of-n sum (the convention of D4 and of the
units really being independent). Evaluation in ``single_string`` mode drops every spare:
k-of-n keeps k units in series, standby keeps one unit.

Results: R(t), MTTF (numerical integral of R, closed-form checks in the tests), block
values, importance measures (Birnbaum, improvement potential, criticality), a seeded Monte
Carlo of the same logic (independent route) and a seeded Monte Carlo of R(t) under
lognormal rate uncertainty (error factor per block).
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
from scipy import integrate

from . import life as L
from ._core import units
from .rates import RateTable

KINDS = ("unit", "series", "parallel", "k_of_n", "standby")
BLOCK_KEYS = {"name", "type", "blocks", "n", "k", "unit", "fit", "mtbf", "weibull", "lognormal",
              "R", "one_shot", "duty", "beta", "dormant_ratio", "coverage", "ef", "source", "note"}


class RBDError(ValueError):
    pass


@dataclass
class Block:
    name: str
    kind: str = "unit"
    children: list["Block"] = field(default_factory=list)
    n: int = 1
    k: int = 1
    life: L.Life | None = None
    one_shot: float = 1.0
    duty: float | None = None
    dormant_ratio: float = 0.0
    beta: float = 0.0
    coverage: float = 1.0
    ef: float | None = None
    source: str = ""

    # -------------------------------------------------------------- structure
    @property
    def identical(self) -> bool:
        return self.kind != "unit" and not self.children

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def find(self, name: str) -> "Block":
        for b in self.walk():
            if b.name == name:
                return b
        raise RBDError(f"no block named {name!r}")

    def unit_lambda(self) -> float:
        """Operating failure rate of the unit (exponential life only)."""
        if self.life is None or not self.life.is_exponential:
            raise RBDError(f"{self.name}: needs an exponential life (fit or mtbf) here")
        return self.life.lam

    def effective_life(self, scale: float = 1.0) -> L.Life:
        """Life law with the duty cycle and an uncertainty scale applied."""
        lf = self.life
        if lf is None:
            raise RBDError(f"{self.name}: no life law")
        if self.duty is None and scale == 1.0:
            return lf
        if not lf.is_exponential:
            if self.duty is not None:
                raise RBDError(f"{self.name}: a duty cycle needs an exponential life")
            return lf
        lam = lf.lam * scale
        if self.duty is not None:
            lam *= self.duty + (1.0 - self.duty) * self.dormant_ratio
        return L.Life("exp", lam=lam)


# ------------------------------------------------------------------ evaluation
def R(b: Block, t: float, single_string: bool = False, fixed: dict[str, float] | None = None,
      scale: dict[str, float] | None = None) -> float:
    """Reliability of block ``b`` at time ``t`` (s).

    ``fixed``: block name -> forced reliability (importance measures).
    ``scale``: block name -> multiplier on that block's unit failure rate (uncertainty).
    """
    if fixed and b.name in fixed:
        return fixed[b.name]
    s = (scale or {}).get(b.name, 1.0)
    if b.kind == "unit":
        return b.one_shot * b.effective_life(s).R(t)
    if not b.identical:
        rs = [R(c, t, single_string, fixed, scale) for c in b.children]
        if b.kind == "series":
            return math.prod(rs)
        if b.kind == "parallel":
            return rs[0] if single_string else 1.0 - math.prod(1.0 - r for r in rs)
        if b.kind == "k_of_n":
            if single_string:
                return math.prod(sorted(rs, reverse=True)[:b.k])
            return L.r_k_of_n_general(rs, b.k)
        raise RBDError(f"{b.name}: {b.kind} needs identical units (n, unit parameters)")
    # identical units
    if b.kind in ("series", "k_of_n", "parallel"):
        k = b.n if b.kind == "series" else (1 if b.kind == "parallel" else b.k)
        if b.beta and not single_string:
            lam = b.effective_life(s).lam
            ri = b.one_shot * math.exp(-(1.0 - b.beta) * lam * t)
            return math.exp(-b.beta * lam * t) * L.r_k_of_n(ri, k, b.n)
        r1 = b.one_shot * b.effective_life(s).R(t)
        if single_string:
            return r1 ** k
        return L.r_k_of_n(r1, k, b.n)
    if b.kind == "standby":
        lam = b.effective_life(s).lam
        if single_string:
            return math.exp(-lam * t)
        lam_i = (1.0 - b.beta) * lam
        if b.n == 2:
            r = L.r_cold_pair(lam_i, t, b.dormant_ratio, b.coverage)
        else:
            r = L.r_standby_markov(lam_i, t, b.n, b.dormant_ratio, b.coverage)
        return math.exp(-b.beta * lam * t) * r
    raise RBDError(f"unknown block kind {b.kind!r}")


def mttf(b: Block, single_string: bool = False) -> float:
    """Mean time to failure, integral of R(t) from 0 to infinity (s). Infinite if R stays > 0."""
    big = 1e19
    if R(b, big, single_string) > 1e-12:
        return math.inf
    f = lambda t: R(b, t, single_string)
    # integrate on a log-spaced set of breakpoints so the tail is resolved
    edges = [0.0] + list(np.geomspace(1e2, big, 35))
    total = 0.0
    for a, c in zip(edges[:-1], edges[1:]):
        val, _ = integrate.quad(f, a, c, limit=200, epsrel=1e-11, epsabs=0.0)
        total += val
    return total


def block_values(root: Block, t: float, single_string: bool = False) -> list[tuple[str, float]]:
    """(name, R) of the root's children (the rows of a block table)."""
    if not root.children:
        return [(root.name, R(root, t, single_string))]
    return [(c.name, R(c, t, single_string)) for c in root.children]


def importance(root: Block, t: float, names: list[str] | None = None) -> list[dict]:
    """Birnbaum I_B = R(sys | b perfect) - R(sys | b failed); improvement potential
    R(sys | b perfect) - R(sys); criticality I_B (1 - R_b) / (1 - R_sys)."""
    rs = R(root, t)
    names = names or [c.name for c in (root.children or [root])]
    out = []
    for nm in names:
        b = root.find(nm)
        rb = R(b, t)
        r1 = R(root, t, fixed={nm: 1.0})
        r0 = R(root, t, fixed={nm: 0.0})
        ib = r1 - r0
        out.append({"block": nm, "R_block": rb, "birnbaum": ib, "improvement_potential": r1 - rs,
                    "criticality": ib * (1.0 - rb) / (1.0 - rs) if rs < 1 else 0.0})
    return out


# ------------------------------------------------------------------ Monte Carlo (independent route)
def _mc_alive(b: Block, t: float, rng: np.random.Generator, n: int) -> np.ndarray:
    if b.kind == "unit":
        lf = b.effective_life()
        shot = rng.random(n) < b.one_shot
        return shot & (lf.sample(rng, n) > t)
    if not b.identical:
        al = [_mc_alive(c, t, rng, n) for c in b.children]
        cnt = np.sum(al, axis=0)
        if b.kind == "series":
            return cnt == len(al)
        if b.kind == "parallel":
            return cnt >= 1
        return cnt >= b.k
    lf = b.effective_life()
    ccf_ok = np.ones(n, bool)
    if b.beta:
        lam = lf.lam
        ccf_ok = rng.exponential(1.0 / (b.beta * lam), n) > t
        lf = L.Life("exp", lam=(1.0 - b.beta) * lam)
    if b.kind in ("series", "k_of_n", "parallel"):
        k = b.n if b.kind == "series" else (1 if b.kind == "parallel" else b.k)
        cnt = np.zeros(n, int)
        for _ in range(b.n):
            cnt += (rng.random(n) < b.one_shot) & (lf.sample(rng, n) > t)
        return ccf_ok & (cnt >= k)
    if b.kind == "standby":
        lam = lf.lam
        end = rng.exponential(1.0 / lam, n)
        ok = np.ones(n, bool)
        for _ in range(b.n - 1):
            td = rng.exponential(1.0 / (b.dormant_ratio * lam), n) if b.dormant_ratio > 0 \
                else np.full(n, np.inf)
            need = end < t
            use = need & ok & (td > end)
            sw = rng.random(n) < b.coverage
            ok &= ~(use & ~sw)
            end = np.where(use & sw, end + rng.exponential(1.0 / lam, n), end)
        return ccf_ok & ok & (end > t)
    raise RBDError(b.kind)


def monte_carlo(root: Block, t: float, n: int = 200_000, seed: int = 20261201) -> tuple[float, float]:
    """Seeded Monte Carlo of the same logic by sampled lifetimes: (R, 1-sigma)."""
    rng = np.random.default_rng(seed)
    r = float(_mc_alive(root, t, rng, n).mean())
    return r, math.sqrt(max(r * (1.0 - r), 1e-300) / n)


def uncertainty(root: Block, t: float, n: int = 2000, seed: int = 20261201,
                quantiles=(0.05, 0.5, 0.95)) -> dict:
    """R(t) under lognormal rate uncertainty. Each block with ``ef`` gets one factor per
    sample (median 1, error factor ef at the 95th percentile), shared by its identical units."""
    blocks = [b for b in root.walk() if b.ef]
    if not blocks:
        return {}
    rng = np.random.default_rng(seed)
    sig = {b.name: L.lognormal_from_error_factor(1.0, b.ef)[1] for b in blocks}
    vals = np.empty(n)
    for i in range(n):
        sc = {nm: math.exp(s * rng.standard_normal()) for nm, s in sig.items()}
        vals[i] = R(root, t, scale=sc)
    return {"n": n, "seed": seed, "mean": float(vals.mean()),
            "quantiles": {f"{q:g}": float(np.quantile(vals, q)) for q in quantiles},
            "blocks": {nm: b.ef for nm, b in ((b.name, b) for b in blocks)}}


# ------------------------------------------------------------------ building from YAML
def _time(v, key: str) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        raise RBDError(f"{key}: give a unit (for example \"{v} h\")")
    return units.parse(v, "time")


def build(spec: dict, rates: RateTable | None = None, dormant_ratio: float | None = None,
          path: str = "root") -> Block:
    """Build a block tree from a mapping (case-file ``root:``)."""
    if not isinstance(spec, dict):
        raise RBDError(f"{path}: a block is a mapping")
    unknown = set(spec) - BLOCK_KEYS
    if unknown:
        raise RBDError(f"{path}: unknown keys {sorted(unknown)}")
    name = str(spec.get("name") or path)
    kind = spec.get("type", "series" if "blocks" in spec else "unit")
    if kind not in KINDS:
        raise RBDError(f"{name}: type must be one of {KINDS}")
    d = spec.get("dormant_ratio", dormant_ratio if dormant_ratio is not None else
                 (rates.dormant_ratio if rates and rates.dormant_ratio is not None else 0.0))
    b = Block(name=name, kind=kind, dormant_ratio=float(d), beta=float(spec.get("beta", 0.0)),
              coverage=float(spec.get("coverage", 1.0)), ef=spec.get("ef"),
              duty=float(spec["duty"]) if "duty" in spec else None, source=str(spec.get("source", "")))
    if "blocks" in spec:
        if kind == "unit" or kind == "standby":
            raise RBDError(f"{name}: {kind} takes identical-unit parameters, not 'blocks'")
        b.children = [build(c, rates, dormant_ratio, f"{name}/{i}") for i, c in enumerate(spec["blocks"])]
        names = [c.name for c in b.walk()]
        if len(names) != len(set(names)):
            dup = sorted({x for x in names if names.count(x) > 1})
            raise RBDError(f"{name}: block names must be unique ({dup})")
        b.k = int(spec.get("k", 1))
        if kind == "k_of_n" and not 1 <= b.k <= len(b.children):
            raise RBDError(f"{name}: need 1 <= k <= number of blocks")
        return b
    # leaf or identical units: life law
    unit = spec.get("unit")
    srcs = []
    if "weibull" in spec:
        w = spec["weibull"]
        b.life = L.Life("weibull", beta=float(w["beta"]), eta=_time(w["eta"], f"{name}.weibull.eta"))
        srcs.append("Weibull")
    elif "lognormal" in spec:
        w = spec["lognormal"]
        b.life = L.Life("lognormal", median=_time(w["median"], f"{name}.lognormal.median"),
                        sigma=float(w["sigma"]))
    elif "R" in spec:
        b.life = L.Life("fixed", r_fixed=float(spec["R"]))
    elif "mtbf" in spec:
        b.life = L.Life("exp", lam=1.0 / _time(spec["mtbf"], f"{name}.mtbf"))
        srcs.append(f"MTBF {spec['mtbf']}")
    elif "fit" in spec:
        b.life = L.Life("exp", lam=L.fit_to_lambda(float(spec["fit"])))
        srcs.append(f"{float(spec['fit']):g} FIT")
    elif rates is not None:
        b.life = L.Life("exp", lam=L.fit_to_lambda(rates.fit(unit)))
        srcs.append(f"{rates.fit(unit):g} FIT ({rates.source(unit)})")
    else:
        raise RBDError(f"{name}: give fit, mtbf, weibull, lognormal or R (or a rates table and unit)")
    if "one_shot" in spec:
        b.one_shot = float(spec["one_shot"])
    elif rates is not None and unit:
        b.one_shot = rates.one_shot(unit)
    if b.one_shot < 1.0:
        srcs.append(f"one-shot {b.one_shot:g}")
    if not b.source:
        b.source = "; ".join(srcs)
    if kind != "unit":
        b.n = int(spec.get("n", 2))
        b.k = int(spec.get("k", 1 if kind in ("parallel", "standby") else b.n))
        if kind == "series":
            b.k = b.n
        if not 1 <= b.k <= b.n:
            raise RBDError(f"{name}: need 1 <= k <= n")
        if kind == "standby":
            if b.one_shot != 1.0:
                raise RBDError(f"{name}: a one-shot inside a cold-standby group is not modelled")
            if not b.life.is_exponential:
                raise RBDError(f"{name}: cold standby needs an exponential life (fit or mtbf)")
        if b.beta and not b.life.is_exponential:
            raise RBDError(f"{name}: the beta factor needs an exponential life")
    elif "n" in spec or "k" in spec:
        raise RBDError(f"{name}: n and k need type series, parallel, k_of_n or standby")
    return b


def apply_variant(spec: dict, variant: dict) -> dict:
    """A sensitivity case: ``set`` (block name -> keys to merge or replace; a mapping with
    ``replace: {...}`` swaps the whole block), ``remove`` (names), ``add`` (blocks appended to
    the root)."""
    allowed = {"name", "set", "remove", "add", "times", "note"}
    unknown = set(variant) - allowed
    if unknown:
        raise RBDError(f"variant {variant.get('name')}: unknown keys {sorted(unknown)}")
    s = copy.deepcopy(spec)
    found: set[str] = set()

    def visit(node: dict) -> dict | None:
        nm = node.get("name")
        if nm in (variant.get("remove") or []):
            found.add(nm)
            return None
        if nm in (variant.get("set") or {}):
            found.add(nm)
            ch = variant["set"][nm]
            if "replace" in ch:
                node = copy.deepcopy(ch["replace"])
            else:
                node = {**node, **ch}
                for k_, v_ in list(node.items()):
                    if v_ is None:
                        del node[k_]
        if "blocks" in node:
            node["blocks"] = [x for x in (visit(c) for c in node["blocks"]) if x is not None]
        return node

    s = visit(s)
    want = set(variant.get("remove") or []) | set(variant.get("set") or {})
    missing = want - found
    if missing:
        raise RBDError(f"variant {variant.get('name')}: no block named {sorted(missing)}")
    if variant.get("add"):
        s.setdefault("blocks", []).extend(copy.deepcopy(variant["add"]))
    return s


def r_curve(root: Block, times: np.ndarray, single_string: bool = False) -> np.ndarray:
    return np.array([R(root, float(t), single_string) for t in times])


Evaluator = Callable[[float], float]


def describe(b: Block) -> str:
    """One-line arrangement text for tables."""
    if b.kind == "unit":
        return "single"
    if b.identical:
        extra = []
        if b.kind == "standby":
            extra.append(f"d={b.dormant_ratio:g}")
            if b.coverage != 1.0:
                extra.append(f"c={b.coverage:g}")
        if b.beta:
            extra.append(f"beta={b.beta:g}")
        base = {"series": f"{b.n} in series", "parallel": f"1 of {b.n} hot",
                "k_of_n": f"{b.k} of {b.n}", "standby": f"cold standby 1+{b.n - 1}"}[b.kind]
        return base + (f" ({', '.join(extra)})" if extra else "")
    return {"series": "series", "parallel": "parallel", "k_of_n": f"{b.k} of {len(b.children)}"}[b.kind] \
        + f" of {len(b.children)} blocks" * (b.kind != "k_of_n")


def as_dict(b: Block) -> dict[str, Any]:
    d: dict[str, Any] = {"name": b.name, "type": b.kind}
    if b.children:
        d["blocks"] = [as_dict(c) for c in b.children]
    else:
        d.update({"n": b.n, "k": b.k, "source": b.source})
    return d
