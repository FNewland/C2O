"""Benchmark wrappers: each returns one number for a ``benchmarks/*.yaml`` file
(``c2o_core.bench``). Functions that run the external programs carry ``requires``.
"""
from __future__ import annotations

import math
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import closed_form as cf
from . import frame as fr
from . import models

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"
FE = ("gmsh", "ccx")


def _fe(fn):
    fn.requires = FE
    return fn


@_fe
def plate_lambda(bc: str, aspect: float, n_short: int, element: str = "S8R") -> float:
    """Fundamental frequency parameter lambda = omega a^2 sqrt(rho h / D) of an FE plate
    (a = 1 m, b = a / aspect, 10 mm aluminium-like plate; lambda is independent of them)."""
    a, b, t, E, nu, rho = 1.0, 1.0 / aspect, 0.01, 70e9, 0.3, 2700.0
    r = models.plate(a, b, t, E, nu, rho, int(n_short), element, bc, 2, tempfile.mkdtemp(prefix="c2o_feb_"))
    D = cf.plate_rigidity(E, t, nu)
    return 2 * math.pi * r["f_Hz"][0] * a * a * math.sqrt(rho * t / D)


@_fe
def wing_panel(n_short: int, element: str = "S8R") -> float:
    """S1 WE 10.1 B1: stowed wing panel 209 x 342 x 1.6 mm FR-4, 0.535 kg, SSSS, f1 (Hz)."""
    a, b, h = 0.209, 0.342, 1.6e-3
    rho = 0.535 / (a * b * h)
    return models.plate(a, b, h, 20e9, 0.13, rho, int(n_short), element, "SSSS", 2,
                        tempfile.mkdtemp(prefix="c2o_feb_"))["f_Hz"][0]


@lru_cache(maxsize=None)
def _cant(kind: str, n_el: int):
    return models.cantilever(kind, 0.366, 0.010, 0.002, 71.7e9, 0.33, 2810.0, n_el, 1.0, 4,
                             tempfile.mkdtemp(prefix="c2o_feb_"))


@_fe
def cantilever(kind: str, n_el: int, out: str) -> float:
    """S1 WE 10.1 B2: 7075 cantilever 366 x 10 x 2 mm, 1 N tip load. ``out``: f1_Hz, f2_Hz,
    tip_defl_mm or root_stress_ratio (FE / beam theory at the Gauss points, S8R only)."""
    r = _cant(kind, int(n_el))
    return {"f1_Hz": r["f_Hz"][0], "f2_Hz": r["f_bend2_Hz"], "tip_defl_mm": r["tip_defl_m"] * 1e3,
            "root_stress_ratio": r.get("root_sxx_max_Pa", float("nan")) / r.get("root_sxx_closed_Pa", 1.0)}[out]


@lru_cache(maxsize=None)
def _bar(n: tuple):
    return models.bar_modes(1.0, 1.5, 8.0, 210000.0, 0.3, 7.8e-9, n, 4, tempfile.mkdtemp(prefix="c2o_feb_"))


@_fe
def ccx_manual_bar(out: str, na: int = 2, nb: int = 2, nl: int = 16) -> float:
    """CalculiX manual cantilever 1 x 1.5 x 8 (E 210 000, nu 0.3, consistent mm-N-t units,
    density 7.8e-9 assumed), C3D20R. ``out``: f1 (cycles/s) or ratio f2/f1."""
    f = _bar((int(na), int(nb), int(nl)))["f_Hz"]
    return f[0] if out == "f1" else f[1] / f[0]


@lru_cache(maxsize=None)
def _frame(nx: int):
    from .cases import _load, build_frame
    case, _ = _load(EXAMPLES / "eosat1_frame_fe.yaml", "c2o.fe_bridge.frame6u/1",
                    {"geometry", "mesh", "rails", "walls", "decks", "units", "analysis", "requirements",
                     "compare"})
    model, _ = build_frame(case)
    model.nx = int(nx)
    wd = Path(tempfile.mkdtemp(prefix="c2o_feb_"))
    b = fr.body(model, fr.mesh_geo(model, wd))
    return fr.fixed_base(model, b, "A", wd, 12, unitg=False)


@_fe
def eosat1_frame(nx: int, out: str) -> float:
    """EOSAT-1 shell model, support A (rail ends), ``out``: f1, f_x1, f_y1 or f_z1 (Hz)."""
    o = _frame(int(nx))
    if out == "f1":
        return o["f"][0]
    return fr.first_axis_mode(o, "xyz".index(out[-2]))[1]


def _sdof_run(fn: float, q: float, m: float = 1.0) -> dict:
    """A one-mode fixed-base result of a mass m on a spring: mass-normalised phi = 1/sqrt(m),
    participation factor G = sqrt(m), so phi G = 1."""
    return {"f": [fn], "part": [[math.sqrt(m), 0, 0, 0, 0, 0]], "mode_disp": [{1: [1 / math.sqrt(m), 0, 0]}]}


class _Flat:
    def __init__(self, w):
        self.w = w

    def value_at(self, f):
        return np.full_like(np.asarray(f, float), self.w)


def sdof_random(fn: float, q: float, asd: float, f_lo: float = 20.0, f_hi: float = 2000.0) -> float:
    """g rms of the modal-superposition route for one oscillator on a flat ASD."""
    return fr.base_random(_sdof_run(fn, q), 1, 0, _Flat(asd), q, (f_lo, f_hi), 400001)["grms"]


def sdof_peak_h(fn: float, q: float) -> float:
    """Peak |H| of the modal-superposition route for one oscillator (S1 F10.48: 10.05 at Q 10)."""
    return fr.base_random(_sdof_run(fn, q), 1, 0, _Flat(1.0), q, (0.5 * fn, 2 * fn), 400001)["peak_H"]


def requires(method: str) -> tuple:
    mod, _, name = method.partition(":")
    if not mod.endswith("bench_cases"):
        return ()
    return getattr(globals()[name], "requires", ())


@_fe
def ccx_manual_buckle(na: int = 2, nb: int = 2, nl: int = 16) -> float:
    """CalculiX manual cantilever 1 x 1.5 x 8 (E 210 000): buckling load under an axial tip load."""
    return models.bar_buckling(1.0, 1.5, 8.0, 210000.0, 0.3, 1.0, (int(na), int(nb), int(nl)),
                               tempfile.mkdtemp(prefix="c2o_feb_"))["P_cr"]


def rigid_random(points: list) -> float:
    """g rms of the modal-superposition route for a unit with no flexible mode (H = 1): the
    input spectrum integrated on the route's frequency grid."""
    from c2o_struct.randvib import PSD
    o = {"f": [1.0e9], "part": [[0.0] * 6], "mode_disp": [{1: [0.0, 0.0, 0.0]}]}
    psd = PSD.from_points(points)
    return fr.base_random(o, 1, 0, psd, 10.0, psd.band, 200001)["grms"]
