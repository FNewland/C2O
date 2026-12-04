"""Lumped stick models: eigenmodes, effective masses, Rayleigh and Dunkerley (TOOL_MAP T3 ``modal``).

A beam along z in [0, L] (Timoshenko elements: Euler-Bernoulli when GA is None),
translational masses lumped at the nodes (distributed masses with half shares at the
ends, point masses split linearly between the two nearest nodes) and single-DOF
oscillators (mass m on a spring tuned to a local frequency) attached at any z. Rotations
carry no mass and are condensed exactly. Supports: ``fixed`` (w and theta at both ends),
``pinned`` (w at both ends), ``cantilever`` (w and theta at z = 0).

Three routes to the first frequency for each model:
  * the generalised eigenproblem K phi = omega^2 M phi (``scipy.linalg.eigh``)
  * Rayleigh's quotient with the static deflection under 1 g (an upper bound)
  * Dunkerley's sum 1/f^2 = sum 1/f_j^2 over each mass alone (a lower bound)
Effective masses use the rigid base-motion vector (ones on translations); their sum
equals the mass that is free to move (the rest sits on the supports).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.linalg import eigh

from ._core import g0

TWO_PI = 2.0 * math.pi


def timoshenko_k(EI: float, GA: float | None, Le: float) -> np.ndarray:
    phi = 0.0 if not GA else 12.0 * EI / (GA * Le ** 2)
    c = EI / ((1.0 + phi) * Le ** 3)
    return c * np.array([[12, 6 * Le, -12, 6 * Le],
                         [6 * Le, (4 + phi) * Le ** 2, -6 * Le, (2 - phi) * Le ** 2],
                         [-12, -6 * Le, 12, -6 * Le],
                         [6 * Le, (2 - phi) * Le ** 2, -6 * Le, (4 + phi) * Le ** 2]])


@dataclass
class ModalResult:
    f: np.ndarray                 # Hz, ascending
    meff: np.ndarray              # kg per mode
    labels: list[str]
    shapes: np.ndarray            # columns, mass-normalised
    mass_free: float
    mass_support: float
    rayleigh: float
    dunkerley: float
    dunkerley_terms: list[tuple[str, float, float]] = field(default_factory=list)

    def table(self, n: int | None = None) -> list[dict]:
        n = n or len(self.f)
        cum = np.cumsum(self.meff)
        return [{"mode": i + 1, "f_hz": float(self.f[i]), "meff_kg": float(self.meff[i]),
                 "meff_pct_total": 100 * float(self.meff[i]) / (self.mass_free + self.mass_support),
                 "cum_meff_kg": float(cum[i])} for i in range(min(n, len(self.f)))]


class StickModel:
    def __init__(self, length: float, EI: float, GA: float | None = None, n_el: int = 20,
                 bc: str = "fixed"):
        if bc not in ("fixed", "pinned", "cantilever"):
            raise ValueError("bc is fixed, pinned or cantilever")
        self.L, self.EI, self.GA, self.n_el, self.bc = length, EI, GA, n_el, bc
        self.masses: list[tuple[str, float, float, str]] = []
        self.oscillators: list[tuple[str, float, float, float]] = []

    def add_mass(self, name: str, mass: float, z: float = 0.0, kind: str = "point") -> "StickModel":
        if kind not in ("point", "dist"):
            raise ValueError("kind is point or dist")
        self.masses.append((name, mass, z, kind))
        return self

    def add_oscillator(self, name: str, mass: float, f_local: float, z: float) -> "StickModel":
        self.oscillators.append((name, mass, f_local, z))
        return self

    def _split(self, z: float) -> tuple[int, float]:
        Le = self.L / self.n_el
        s = z / Le
        if not (-1e-12 <= s <= self.n_el + 1e-12):
            raise ValueError(f"position {z} outside the beam [0, {self.L}]")
        i = min(int(math.floor(s)), self.n_el - 1)
        return i, s - i

    def matrices(self):
        """Condensed stiffness and lumped mass on the free translational DOFs."""
        n_el = self.n_el
        nn, Le = n_el + 1, self.L / n_el
        nb, no = 2 * nn, len(self.oscillators)
        N = nb + no
        K = np.zeros((N, N))
        for e in range(n_el):
            idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
            K[np.ix_(idx, idx)] += timoshenko_k(self.EI, self.GA, Le)
        m_node = np.zeros(nn)
        for _, mass, z, kind in self.masses:
            if kind == "dist":
                m_node += mass / n_el * np.r_[0.5, np.ones(n_el - 1), 0.5]
            else:
                i, fr = self._split(z)
                m_node[i] += mass * (1 - fr)
                m_node[i + 1] += mass * fr
        M = np.zeros(N)
        M[0:nb:2] = m_node
        labels = [f"w@{1e3 * z:.0f}mm" if k == 0 else f"th@{1e3 * z:.0f}mm"
                  for z in np.linspace(0, self.L, nn) for k in range(2)]
        for j, (name, mass, f_loc, z) in enumerate(self.oscillators):
            k_loc = mass * (TWO_PI * f_loc) ** 2
            i, fr = self._split(z)
            t = np.zeros(N)
            t[2 * i], t[2 * i + 2], t[nb + j] = 1 - fr, fr, -1.0
            K += k_loc * np.outer(t, t)
            M[nb + j] = mass
            labels.append(name)
        fixed = {"fixed": [0, 1, nb - 2, nb - 1], "pinned": [0, nb - 2], "cantilever": [0, 1]}[self.bc]
        free = [i for i in range(N) if i not in fixed]
        Kf, Mf = K[np.ix_(free, free)], M[free]
        rot = [k for k, i in enumerate(free) if i < nb and i % 2 == 1]
        tra = [k for k in range(len(free)) if k not in rot]
        Ktt, Ktr, Krr = Kf[np.ix_(tra, tra)], Kf[np.ix_(tra, rot)], Kf[np.ix_(rot, rot)]
        Kc = Ktt - Ktr @ np.linalg.solve(Krr, Ktr.T) if rot else Ktt
        mc = Mf[tra]
        m_support = float(sum(M[i] for i in fixed if i % 2 == 0 and i < nb))
        return Kc, mc, [labels[free[k]] for k in tra], m_support

    def solve(self) -> ModalResult:
        K, m, labels, m_sup = self.matrices()
        keep = m > 0
        # massless translational DOFs (none in practice) would need static condensation as well
        if not keep.all():
            Kmm, Kms, Kss = K[np.ix_(keep, keep)], K[np.ix_(keep, ~keep)], K[np.ix_(~keep, ~keep)]
            K = Kmm - Kms @ np.linalg.solve(Kss, Kms.T)
            m = m[keep]
            labels = [lab for lab, k in zip(labels, keep) if k]
        M = np.diag(m)
        lam, phi = eigh(K, M)
        f = np.sqrt(np.clip(lam, 0, None)) / TWO_PI
        L = phi.T @ M @ np.ones(len(m))
        meff = L ** 2
        u = np.linalg.solve(K, m * g0)
        f_ray = math.sqrt(g0 * np.sum(m * u) / np.sum(m * u ** 2)) / TWO_PI
        flex = np.linalg.inv(K)
        terms = [(labels[j], float(m[j]), 1.0 / (TWO_PI * math.sqrt(flex[j, j] * m[j])))
                 for j in range(len(m))]
        f_dunk = 1.0 / math.sqrt(sum(1.0 / t[2] ** 2 for t in terms))
        return ModalResult(f, meff, labels, phi, float(m.sum()), m_sup, f_ray, f_dunk, terms)


def bench_cantilever_f1(E: float, rho: float, b: float, h: float, L: float, n_el: int = 60) -> float:
    """Benchmark wrapper: uniform cantilever, lumped-mass Euler-Bernoulli stick model."""
    sm = StickModel(L, E * b * h ** 3 / 12.0, None, n_el, "cantilever")
    sm.add_mass("beam", rho * b * h * L, 0.0, "dist")
    return float(sm.solve().f[0])


def bench_cantilever_rayleigh(E: float, rho: float, b: float, h: float, L: float, n_el: int = 60) -> float:
    sm = StickModel(L, E * b * h ** 3 / 12.0, None, n_el, "cantilever")
    sm.add_mass("beam", rho * b * h * L, 0.0, "dist")
    return sm.solve().rayleigh
