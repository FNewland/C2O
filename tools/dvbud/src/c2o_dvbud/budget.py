"""Manoeuvre-by-manoeuvre dv budget: margins, capability, propellant burn by burn.

Margin roll-up (``MarginStep``): each step adds ``pct`` of either the deterministic subtotal
(``on: subtotal``) or the running sum so far (``on: running``). EOSAT-1's prop.yaml uses 5 %
on the subtotal (ECSS Phase-C margin) and then a 10 % reserve on the sum.

Propellant check: the lines are burned in mission order with the blow-down model. A line with
``margin_inline`` true burns its dv times the margin factor; a line with it false (EOSAT-1's
disposal) burns its nominal dv, and its share of the margins is burned at the end, so the
check shows what is left after the nominal disposal and after the disposal margins.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .blowdown import BlowdownSystem
from .finite_burn import loss as finite_loss
from .rocket import capability as rocket_capability


@dataclass
class Line:
    name: str
    dv: float                         # m/s, deterministic value
    basis: str = ""                   # how the value was obtained
    burns: int = 1                    # executed as this many equal burns
    margin_inline: bool = True
    loss_kind: str = "sma"            # "sma" or "perigee" (finite-burn loss estimate)
    thrust_law: str = "tracking"      # "tracking" or "inertial"
    kind: str = "given"
    method_status: str = "benchmarked"   # or "engineering estimate"

    def to_dict(self) -> dict:
        return {"name": self.name, "dv_m_s": self.dv, "basis": self.basis, "burns": self.burns,
                "margin_inline": self.margin_inline, "kind": self.kind, "method_status": self.method_status}


@dataclass
class MarginStep:
    name: str
    pct: float
    on: str = "subtotal"              # "subtotal" or "running"

    def __post_init__(self):
        if self.on not in ("subtotal", "running"):
            raise ValueError("margin 'on' is 'subtotal' or 'running'")


ECSS_PLUS_RESERVE = [MarginStep("ECSS Phase-C margin", 5.0, "subtotal"),
                     MarginStep("ops / dispersion reserve", 10.0, "running")]


@dataclass
class Budget:
    lines: list[Line]
    margins: list[MarginStep] = field(default_factory=lambda: list(ECSS_PLUS_RESERVE))

    @property
    def subtotal(self) -> float:
        return sum(l.dv for l in self.lines)

    def margin_amounts(self) -> list[tuple[MarginStep, float]]:
        out, running = [], self.subtotal
        for m in self.margins:
            base = self.subtotal if m.on == "subtotal" else running
            amt = base * m.pct / 100.0
            out.append((m, amt))
            running += amt
        return out

    @property
    def total(self) -> float:
        return self.subtotal + sum(a for _, a in self.margin_amounts())

    @property
    def factor(self) -> float:
        return self.total / self.subtotal if self.subtotal else 1.0

    def capability(self, system: BlowdownSystem, floor: float = 0.0) -> dict:
        isp_mean = 0.5 * (system.isp_bol + system.isp_eol)
        caps = {"mean_isp": rocket_capability(system.m_dry, system.m_prop, isp_mean),
                "blowdown": system.capability(),
                "blowdown_floor": system.capability(floor)}
        return {k: {"capability_m_s": v, "margin_m_s": v - self.total,
                    "margin_pct": 100.0 * (v - self.total) / self.total} for k, v in caps.items()}

    def propellant_check(self, system: BlowdownSystem, floor: float = 0.0, n: float | None = None) -> dict:
        """Burn the lines in order; ``n`` (mean motion, rad/s) adds finite-burn loss estimates."""
        f = self.factor
        m_p = system.m_prop
        rows, deferred = [], []
        exhausted = False

        def do(name, dv_line, nburn, line, share=False):
            nonlocal m_p, exhausted
            per = dv_line / nburn
            for k in range(nburn):
                r = system.burn(m_p, per, floor)
                row = {"line": name, "burn": k + 1, "of": nburn, "dv_m_s": per,
                       "m_p_before_kg": r.m_p_before, "m_p_after_kg": r.m_p_after, "used_kg": r.used,
                       "t_s": r.t, "p_before_bar": r.p_before / 1e5, "p_after_bar": r.p_after / 1e5,
                       "thrust_before_N": r.thrust_before, "thrust_after_N": r.thrust_after,
                       "isp_mean_s": r.isp_mean, "exhausted": r.exhausted, "margin_share": share}
                if n is not None and per > 0:
                    fl = finite_loss(per, r.t, n, line.loss_kind, line.thrust_law)
                    row.update(arc_deg=fl["arc_deg"], loss_fraction=fl["loss_fraction"],
                               loss_dv_m_s=fl["dv_equivalent"])
                rows.append(row)
                exhausted |= r.exhausted
                m_p = r.m_p_after

        for line in self.lines:
            if line.margin_inline:
                do(line.name, line.dv * f, line.burns, line)
            else:
                do(line.name, line.dv, line.burns, line)
                deferred.append(line)
        left_nominal = m_p
        for line in deferred:
            do(f"{line.name} (margin share)", line.dv * (f - 1.0), 1, line, share=True)
        p, isp, thr = system.state(m_p)
        return {"burns": rows, "left_after_nominal_kg": left_nominal, "left_kg": m_p,
                "p_left_bar": p / 1e5, "floor_kg": floor, "exhausted": exhausted,
                "used_kg": system.m_prop - m_p,
                "finite_burn_loss_m_s": sum(r.get("loss_dv_m_s", 0.0) for r in rows)}

    def table(self) -> list[dict]:
        rows = [l.to_dict() for l in self.lines]
        rows.append({"name": "subtotal", "dv_m_s": self.subtotal})
        for m, a in self.margin_amounts():
            rows.append({"name": f"{m.name} ({m.pct:g} % of {m.on})", "dv_m_s": a})
        rows.append({"name": "total", "dv_m_s": self.total})
        return rows


def remaining_capability(system: BlowdownSystem, m_p: float, floor: float = 0.0) -> float:
    """dv still available from propellant state m_p, m/s."""
    return system.capability(floor, m_p)


__all__ = ["Line", "MarginStep", "Budget", "ECSS_PLUS_RESERVE", "remaining_capability"]
