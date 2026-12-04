"""Trace current capacity: IPC-2221 chart fit and the Brooks-Adam fits to IPC-2152 data.

Two methods, both closed forms in mils and amperes as their sources print them:

``ipc2221``
    I = k dT^0.44 A^0.725, A in mil^2, k = 0.048 (external) or 0.024 (internal); the curve fit
    of the IPC-2221 charts printed with the Advanced Circuits calculator, which also gives
    width = A / (1.378 mil/oz x copper weight). The charts date from 1956 NBS measurements
    in air; the internal factor of one half is a rule, not a measurement.

``brooks_adam``
    dT = K I^a W^b Th^c (W, Th in mil), the closed forms Brooks and Adam (2015) fitted to the
    IPC-2152 (2009) charts: external all weights, Eq. 3-2, K = 215.3, a = 2, b = -1.15,
    c = -1.0; internal and vacuum by copper weight, Table 3-1 and Appendix 6. IPC-2152 itself
    publishes charts, not equations, and the charts are copyright IPC; the tool holds only the
    published fit coefficients (``data/brooks_adam_2015.yaml``). The vacuum rows carry status
    ``C``: the paper prints the thickness exponent as +1.52 in Table 3-1 and -1.52 in
    Appendix 6 (the tool uses -1.52, the only sign for which a thicker trace runs cooler);
    any result that uses them says ``[TO CONFIRM]``.

A spacecraft board runs in vacuum, where the convection that the air charts include is
absent. ``environment: vacuum`` is therefore the default in the case files; the result says
which row it used.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml
from scipy.optimize import brentq

from .qty import MIL, OZ_THICKNESS_M

DATA = Path(__file__).resolve().parent / "data"
K_EXT_2221, K_INT_2221, B_2221, C_2221 = 0.048, 0.024, 0.44, 0.725


# ---------------------------------------------------------------- IPC-2221
def ipc2221_current(width_m: float, thickness_m: float, dt_k: float, internal: bool = False) -> float:
    """Current (A) for a temperature rise ``dt_k`` (K), IPC-2221 chart fit."""
    if width_m <= 0 or thickness_m <= 0 or dt_k <= 0:
        raise ValueError("width, thickness and temperature rise must be positive")
    a_mil2 = (width_m / MIL) * (thickness_m / MIL)
    k = K_INT_2221 if internal else K_EXT_2221
    return k * dt_k ** B_2221 * a_mil2 ** C_2221


def ipc2221_width(current_a: float, thickness_m: float, dt_k: float, internal: bool = False) -> float:
    """Width (m) for a current at a temperature rise, IPC-2221 chart fit (closed-form inverse)."""
    if current_a <= 0 or thickness_m <= 0 or dt_k <= 0:
        raise ValueError("current, thickness and temperature rise must be positive")
    k = K_INT_2221 if internal else K_EXT_2221
    a_mil2 = (current_a / (k * dt_k ** B_2221)) ** (1.0 / C_2221)
    return a_mil2 / (thickness_m / MIL) * MIL


def ipc2221_width_oz(current_a: float, weight_oz: float, dt_k: float, internal: bool = False) -> float:
    """The Advanced Circuits form: width = area / (1.378 mil/oz x oz)."""
    return ipc2221_width(current_a, weight_oz * OZ_THICKNESS_M, dt_k, internal)


# ---------------------------------------------------------------- Brooks and Adam (IPC-2152 data)
@dataclass(frozen=True)
class FitRow:
    environment: str          # external | internal | vacuum
    weight_oz: float | None   # None = all weights
    width_mil: float | None   # nominal width of a width-dependent constant, None = all widths
    K: float
    a: float                  # current exponent
    b: float                  # width exponent
    c: float                  # thickness exponent
    clause: str
    status: str               # V | C

    def cite(self) -> str:
        w = f" {self.weight_oz:g} oz" if self.weight_oz is not None else ""
        return (f"Brooks & Adam 2015, {self.clause} ({self.environment}{w})"
                + (" [TO CONFIRM]" if self.status != "V" else ""))

    def dt(self, current_a: float, width_m: float, thickness_m: float) -> float:
        return self.K * current_a ** self.a * (width_m / MIL) ** self.b * (thickness_m / MIL) ** self.c

    def width(self, current_a: float, thickness_m: float, dt_k: float) -> float:
        return (dt_k / (self.K * current_a ** self.a * (thickness_m / MIL) ** self.c)) ** (1.0 / self.b) * MIL

    def current(self, width_m: float, thickness_m: float, dt_k: float) -> float:
        return (dt_k / (self.K * (width_m / MIL) ** self.b * (thickness_m / MIL) ** self.c)) ** (1.0 / self.a)


@lru_cache(maxsize=None)
def _fits() -> tuple[FitRow, ...]:
    doc = yaml.safe_load((DATA / "brooks_adam_2015.yaml").read_text(encoding="utf-8"))
    return tuple(FitRow(r["environment"], r.get("weight_oz"), r.get("width_mil"), float(r["K"]),
                        float(r["a"]), float(r["b"]), float(r["c"]), r["clause"], r["status"])
                 for r in doc["fits"])


def fit_source() -> dict:
    doc = yaml.safe_load((DATA / "brooks_adam_2015.yaml").read_text(encoding="utf-8"))
    return {k: v for k, v in doc.items() if k != "fits"}


def candidate_rows(environment: str, thickness_m: float) -> list[FitRow]:
    """Fit rows that apply to a copper weight.

    A weight that is tabulated uses its own rows. A weight between two tabulated weights uses
    the rows of both neighbours and the caller takes the hotter result (the vacuum data have
    no 1 oz row, so 1 oz in vacuum is bracketed by 0.5 oz and 2 oz). Outside the table the
    nearest weight is used.
    """
    if environment not in ("external", "internal", "vacuum"):
        raise ValueError("environment must be external, internal or vacuum")
    rows = [r for r in _fits() if r.environment == environment]
    if all(r.weight_oz is None for r in rows):
        return rows
    w = thickness_m / OZ_THICKNESS_M
    weights = sorted({r.weight_oz for r in rows})
    hit = [x for x in weights if abs(x - w) <= 0.05 * x]
    if hit:
        sel = hit[:1]
    else:
        lo = [x for x in weights if x < w]
        hi = [x for x in weights if x > w]
        sel = ([lo[-1]] if lo else []) + ([hi[0]] if hi else [])
    return [r for r in rows if r.weight_oz in sel]


def _band(rows: list[FitRow], width_m: float) -> list[FitRow]:
    """Within one weight, keep the width-banded row nearest (in log width) to ``width_m``."""
    out = []
    for wt in sorted({r.weight_oz for r in rows}, key=lambda x: (x is None, x)):
        same = [r for r in rows if r.weight_oz == wt]
        if len(same) == 1 or any(r.width_mil is None for r in same):
            out.append(same[0])
        else:
            w_mil = width_m / MIL
            out.append(min(same, key=lambda r: abs(math.log(r.width_mil / w_mil))))
    return out


def brooks_adam_dt(current_a: float, width_m: float, thickness_m: float,
                   environment: str = "external") -> tuple[float, FitRow]:
    """Temperature rise (K) of a trace, dT = K I^a W^b Th^c with W, Th in mil (hottest
    applicable row)."""
    if current_a <= 0 or width_m <= 0 or thickness_m <= 0:
        raise ValueError("current, width and thickness must be positive")
    rows = _band(candidate_rows(environment, thickness_m), width_m)
    return max(((r.dt(current_a, width_m, thickness_m), r) for r in rows), key=lambda x: x[0])


def brooks_adam_current(width_m: float, thickness_m: float, dt_k: float,
                        environment: str = "external") -> tuple[float, FitRow]:
    """Current for a temperature rise (closed-form inverse; smallest over applicable rows)."""
    rows = _band(candidate_rows(environment, thickness_m), width_m)
    return min(((r.current(width_m, thickness_m, dt_k), r) for r in rows), key=lambda x: x[0])


def brooks_adam_width(current_a: float, thickness_m: float, dt_k: float,
                      environment: str = "external") -> tuple[float, FitRow]:
    """Width for a current at a temperature rise (closed-form inverse, widest over applicable
    rows; a width-banded constant is re-selected at the width found)."""
    best = None
    for r0 in candidate_rows(environment, thickness_m):
        w = r0.width(current_a, thickness_m, dt_k)
        r = _band([x for x in candidate_rows(environment, thickness_m) if x.weight_oz == r0.weight_oz], w)[0]
        w = r.width(current_a, thickness_m, dt_k)
        if best is None or w > best[0]:
            best = (w, r)
    return best


def width_numeric(current_a: float, thickness_m: float, dt_k: float, method: str,
                  environment: str = "external") -> float:
    """Width by root finding on the forward relation (independent route for the tests)."""
    if method == "ipc2221":
        f = lambda w: ipc2221_current(w, thickness_m, dt_k, environment != "external") - current_a  # noqa: E731
    else:
        f = lambda w: brooks_adam_dt(current_a, w, thickness_m, environment)[0] - dt_k  # noqa: E731
    return brentq(f, 1e-7, 1.0, xtol=1e-15, rtol=1e-13)


@dataclass
class WidthResult:
    current_a: float
    thickness_m: float
    dt_k: float
    layer: str                 # external | internal
    environment: str           # air | vacuum
    width_ipc2221_m: float
    width_brooks_adam_m: float
    rows: tuple
    governing: str

    @property
    def width_m(self) -> float:
        return max(self.width_ipc2221_m, self.width_brooks_adam_m)

    def to_dict(self) -> dict:
        return {"current_a": self.current_a, "copper_um": self.thickness_m * 1e6,
                "copper_oz": self.thickness_m / OZ_THICKNESS_M, "dt_K": self.dt_k,
                "layer": self.layer, "environment": self.environment,
                "width_ipc2221_mm": self.width_ipc2221_m * 1e3,
                "width_brooks_adam_mm": self.width_brooks_adam_m * 1e3,
                "width_mm": self.width_m * 1e3, "governing": self.governing,
                "fit": self.rows[0].cite()}


def required_width(current_a: float, thickness_m: float, dt_k: float, layer: str = "external",
                   environment: str = "vacuum") -> WidthResult:
    """Width that satisfies both methods (the larger governs).

    ``layer`` external/internal selects the IPC-2221 constant and, in air, the Brooks-Adam
    row; ``environment`` vacuum selects the Brooks-Adam vacuum row for either layer (the
    IPC-2152 vacuum data are for external traces on a board in vacuum).
    """
    if layer not in ("external", "internal"):
        raise ValueError("layer must be external or internal")
    if environment not in ("air", "vacuum"):
        raise ValueError("environment must be air or vacuum")
    w1 = ipc2221_width(current_a, thickness_m, dt_k, internal=(layer == "internal"))
    env = "vacuum" if environment == "vacuum" else layer
    w2, row = brooks_adam_width(current_a, thickness_m, dt_k, env)
    gov = "ipc2221" if w1 >= w2 else "brooks_adam"
    return WidthResult(current_a, thickness_m, dt_k, layer, environment, w1, w2, (row,), gov)
