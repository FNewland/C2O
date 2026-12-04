"""Ground-test coverage of a set of operations cards, and the duration of a functional test.

``coverage`` counts, per card and in total, the steps, ``**TC:**`` lines and
``**Verify:**`` lines inside the steps, split by the ground class of each step:

  G  runnable on the bench with the EGSE as it is
  S  runnable on the bench only with a stimulus (solar-array simulator, RF SCOE,
     GPS signal simulator, lamp, dummy load)
  O  orbit only

The classification is an engineering judgement supplied in the case file, one
letter (or letter and reason) per step; the tool only counts and checks that
every step is classified. A ``variant`` moves named steps to another class
(for example "no GPS signal simulator": S -> O).

``duration_h`` is the unit-time model of V1 Chapter 8 (set-up plus a time per
telecommand and per verification). No published benchmark exists for it, so
every number it produces is labelled "engineering estimate".
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .card import Card
from .procedure import CLASSES, _classification

ENGINEERING_ESTIMATE = "engineering estimate"


@dataclass
class CardCoverage:
    card: str
    title: str
    steps: int
    tc: int
    verify: int
    by_class: dict[str, dict[str, int]]
    classification: dict[str, tuple[str, str]]
    outside: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"card": self.card, "title": self.title, "steps": self.steps, "tc": self.tc,
                "verify": self.verify, "by_class": self.by_class,
                "classification": {k: list(v) for k, v in self.classification.items()},
                "outside_steps": self.outside}


def card_coverage(card: Card, classification) -> CardCoverage:
    cls = _classification(classification, card)
    by = {k: {"steps": 0, "tc": 0, "verify": 0} for k in CLASSES}
    for st in card.steps:
        k = cls[st.id][0]
        by[k]["steps"] += 1
        by[k]["tc"] += len(st.of("tc"))
        by[k]["verify"] += len(st.of("verify"))
    return CardCoverage(card.id, card.title, len(card.steps), card.count("tc"), card.count("verify"),
                        by, cls, {k: v for k, v in card.outside.items() if k in ("tc", "verify")})


def totals(cards: list[CardCoverage]) -> dict:
    t = {"cards": len(cards), "steps": 0, "tc": 0, "verify": 0,
         "by_class": {k: {"steps": 0, "tc": 0, "verify": 0} for k in CLASSES},
         "tc_outside_steps": 0, "verify_outside_steps": 0}
    for c in cards:
        t["steps"] += c.steps
        t["tc"] += c.tc
        t["verify"] += c.verify
        t["tc_outside_steps"] += c.outside.get("tc", 0)
        t["verify_outside_steps"] += c.outside.get("verify", 0)
        for k in CLASSES:
            for q in ("steps", "tc", "verify"):
                t["by_class"][k][q] += c.by_class[k][q]
    n = t["steps"] or 1
    t["share_pct"] = {k: 100.0 * t["by_class"][k]["steps"] / n for k in CLASSES}
    return t


def variant(cards: list[CardCoverage], moves: list[dict]) -> dict:
    """Move steps to another class: ``moves = [{card, steps: [...], to: O}]``."""
    base = totals(cards)
    by = {k: dict(v) for k, v in base["by_class"].items()}
    n_moved = 0
    index = {c.card: c for c in cards}
    for mv in moves:
        cov = index.get(mv["card"])
        if cov is None:
            raise ValueError(f"variant: unknown card {mv['card']!r}")
        to = mv["to"]
        if to not in CLASSES:
            raise ValueError(f"variant: class must be G, S or O, not {to!r}")
        for sid in mv["steps"]:
            sid = str(sid)
            if sid not in cov.classification:
                raise ValueError(f"variant: {mv['card']} has no step {sid!r}")
            frm = cov.classification[sid][0]
            if frm == to:
                continue
            by[frm]["steps"] -= 1
            by[to]["steps"] += 1
            n_moved += 1
    n = base["steps"] or 1
    return {"moved": n_moved, "by_class": by, "share_pct": {k: 100.0 * by[k]["steps"] / n for k in CLASSES}}


def duration_h(n_tc: int, n_verify: int, setup_min: float = 60.0, tc_min: float = 1.0,
               verify_min: float = 0.5) -> float:
    """Functional-test duration (h) = (set-up + n_tc t_tc + n_verify t_verify) / 60.

    Engineering estimate (V1 Chapter 8 unit times are assumptions, not measured)."""
    if min(n_tc, n_verify) < 0 or min(setup_min, tc_min, verify_min) < 0:
        raise ValueError("counts and unit times must be non-negative")
    return (setup_min + tc_min * n_tc + verify_min * n_verify) / 60.0
