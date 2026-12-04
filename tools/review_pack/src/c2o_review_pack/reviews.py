"""Review names, their order in the lifecycle and the phase a margin policy is read under.

From ``data/reviews.yaml`` (D2 Appendix E Table E.2). ``IOV`` is an alias of the CRR, as in
``c2o_se_trace`` (in-orbit verification lines close at the commissioning results review).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data" / "reviews.yaml"
ALIASES = {"IOV": "CRR"}


class ReviewError(ValueError):
    pass


@lru_cache(maxsize=1)
def catalogue() -> dict:
    d = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    if d.get("schema") != "c2o.review_pack.reviews/1":
        raise ReviewError(f"{DATA}: bad schema")
    return d


def reviews() -> list[dict]:
    return list(catalogue()["reviews"])


def questions() -> list[dict]:
    return list(catalogue()["questions"])


def canonical(name: str) -> str:
    n = str(name).strip().upper()
    n = ALIASES.get(n, n)
    if n not in {r["id"] for r in reviews()}:
        raise ReviewError(f"unknown review {name!r}; known: {[r['id'] for r in reviews()]}")
    return n


def order_of(name: str) -> int:
    if name == "*":
        return -1
    ids = [r["id"] for r in reviews()]
    return ids.index(canonical(name))


def info(name: str) -> dict:
    c = canonical(name)
    return next(r for r in reviews() if r["id"] == c)


def margin_phase(name: str) -> str:
    return str(info(name)["margin_phase"])
