"""Separation timeline: deployment and first-RF times against the dispenser rules.

Times are seconds from separation (deployment-switch release). A design is a
deployables timer plus the step durations the flight software runs after it
before the first emission (for EOSAT-1: POWER_STABILIZE 30 s, ANTENNA_DEPLOY
60 s, BEACON_START 10 s, books/V2 Ch. 10 from manual/09_leop.md section 3.1), or
a separate transmitter-enable timer.

A hardware timer with relative tolerance ``tol`` can run fast by that fraction,
so the nominal value that still meets a delay ``req`` on its fast limit is
``req / (1 - tol)``; a nominal ``t`` covers a tolerance of ``1 - req / t``.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TimerDesign:
    name: str
    deploy_timer_s: float
    rf_steps_s: list[tuple[str, float]] = field(default_factory=list)
    tx_timer_s: float | None = None          # separate transmitter-enable timer

    @property
    def deploy_s(self) -> float:
        return self.deploy_timer_s

    @property
    def first_rf_s(self) -> float:
        if self.tx_timer_s is not None:
            return self.tx_timer_s
        return self.deploy_timer_s + sum(dt for _, dt in self.rf_steps_s)

    @property
    def steps_after_timer_s(self) -> float:
        return sum(dt for _, dt in self.rf_steps_s)


def min_nominal(required_s: float, tol: float) -> float:
    """Nominal timer value whose fast limit (1 - tol) still meets ``required_s``."""
    if not 0 <= tol < 1:
        raise ValueError("tolerance must be in [0, 1)")
    return required_s / (1.0 - tol)


def tolerance_covered(nominal_s: float, required_s: float) -> float:
    """Largest fast-running tolerance a nominal timer value covers (may be negative)."""
    return 1.0 - required_s / nominal_s


def single_timer_for_rf(required_rf_s: float, steps_after_timer_s: float) -> float:
    """Deployables timer value that puts the first RF exactly at the required delay."""
    return required_rf_s - steps_after_timer_s
