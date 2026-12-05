"""The lumped-parameter network: nodes, conductors, radiative couplings, surfaces.

The description is the ``network:`` block of the simulator's ``tcs.yaml``
(``sim/configs/eosat1/subsystems/tcs.yaml``) read as data, so the book's cases
and the flying simulator use one network. Nothing from ``sim/`` is imported.

Node equation (TOOL_MAP T6, written from the published design note)::

    C_i dT_i/dt = Q_ext,i + P_i + sum_j G_ij (T_j - T_i)
                + sum_j R_ij sigma (T_j^4 - T_i^4) - sum_s eps_s A_s sigma T_i^4

``R_ij`` is the internal radiative coupling (eps A)_eff in m^2. External
surfaces radiate to a 0 K sink. All quantities SI (K, W, J/K, W/K, m^2).
"""
from __future__ import annotations

from pathlib import Path

import math
from dataclasses import dataclass, field, replace
from typing import Iterable, Mapping

import numpy as np

from ._core import SIGMA_SB

SIGMA = float(SIGMA_SB)
K0 = 273.15

_SPEC_KEYS = {"nodes", "surfaces", "conductors", "radiative", "stowed_wing_contact_w_per_k",
              # keys of the simulator's tcs.yaml block the tool reads past (they drive the
              # simulator's EPS coupling, noise and FDIR, not the network physics)
              "sensor_noise_k", "integration", "dissipation", "residual_node", "heater_nodes",
              "battery_heat", "fpa", "wing_panels", "default_dissipation_w", "cold_soak", "note"}


class NetworkError(ValueError):
    pass


@dataclass(frozen=True)
class Surface:
    node: str
    area: float                 # m^2
    alpha: float                # solar absorptance (area-weighted over coatings)
    eps: float                  # IR emittance (area-weighted)
    normal: tuple[float, float, float] | None = None   # body frame; None for a tracking wing
    wing: str | None = None
    side: str = "front"
    array_face: str | None = None

    @property
    def epsA(self) -> float:
        return self.eps * self.area


@dataclass(frozen=True)
class Link:
    a: str
    b: str
    value: float                # G in W/K (conductor) or (eps A)_eff in m^2 (radiative)

    @property
    def label(self) -> str:
        return f"{self.a}-{self.b}"


@dataclass(frozen=True)
class Heater:
    """Thermostat-controlled heater (temperatures in K)."""
    name: str
    node: str
    power: float
    on: float
    off: float

    def __post_init__(self):
        if self.off <= self.on:
            raise NetworkError(f"heater {self.name}: OFF {self.off} K must be above ON {self.on} K")


@dataclass
class Network:
    names: list[str]
    C: np.ndarray
    conductors: list[Link]
    radiative: list[Link] = field(default_factory=list)
    surfaces: list[Surface] = field(default_factory=list)
    heaters: dict[str, Heater] = field(default_factory=dict)
    initial: np.ndarray | None = None
    stowed_contact: float | None = None
    source: str = ""

    def __post_init__(self):
        self.C = np.asarray(self.C, float)
        if len(set(self.names)) != len(self.names):
            raise NetworkError("duplicate node names")
        if self.C.shape != (len(self.names),) or np.any(self.C <= 0):
            raise NetworkError("every node needs a capacitance > 0 J/K")
        for lk in list(self.conductors) + list(self.radiative):
            for nm in (lk.a, lk.b):
                if nm not in self.idx:
                    raise NetworkError(f"link {lk.label}: unknown node {nm!r}")
            if lk.value < 0:
                raise NetworkError(f"link {lk.label}: negative value")
        for s in self.surfaces:
            if s.node not in self.idx:
                raise NetworkError(f"surface on unknown node {s.node!r}")
        for h in self.heaters.values():
            if h.node not in self.idx:
                raise NetworkError(f"heater {h.name} on unknown node {h.node!r}")
        self._build()

    # ------------------------------------------------------------------ matrices
    @property
    def idx(self) -> dict[str, int]:
        return {n: i for i, n in enumerate(self.names)}

    @property
    def n(self) -> int:
        return len(self.names)

    def _build(self) -> None:
        n, ix = self.n, self.idx
        self.G = np.zeros((n, n))
        for lk in self.conductors:
            i, j = ix[lk.a], ix[lk.b]
            self.G[i, j] += lk.value
            self.G[j, i] += lk.value
        self.R = np.zeros((n, n))
        for lk in self.radiative:
            i, j = ix[lk.a], ix[lk.b]
            self.R[i, j] += lk.value
            self.R[j, i] += lk.value
        self.emit = np.zeros(n)
        for s in self.surfaces:
            self.emit[ix[s.node]] += s.epsA

    def net_flow(self, T: np.ndarray, q_ext: np.ndarray, P: np.ndarray) -> np.ndarray:
        """Net heat into each node (W) at temperatures ``T`` (K)."""
        T4 = T ** 4
        f = q_ext + P - self.emit * SIGMA * T4
        f = f + self.G @ T - self.G.sum(1) * T
        f = f + SIGMA * (self.R @ T4 - self.R.sum(1) * T4)
        return f

    def jacobian(self, T: np.ndarray) -> np.ndarray:
        """d(net_flow)/dT (W/K), analytic (the 4 sigma eps A T^3 terms)."""
        T3 = T ** 3
        J = self.G - np.diag(self.G.sum(1))
        J = J + 4 * SIGMA * (self.R * T3[None, :]) - np.diag(4 * SIGMA * self.R.sum(1) * T3)
        J = J - np.diag(4 * SIGMA * self.emit * T3)
        return J

    def conductance_to_neighbours(self, T_ref: float = 288.15) -> np.ndarray:
        """Per node: sum of G + linearised internal radiation 4 sigma (eps A) T^3 (W/K)."""
        return self.G.sum(1) + 4 * SIGMA * T_ref ** 3 * self.R.sum(1)

    def time_constants(self, T_ref: float = 288.15) -> dict[str, float]:
        """Node time constant C / (sum G + 4 sigma T^3 (sum R + eps A_ext)) (s)."""
        k = self.G.sum(1) + 4 * SIGMA * T_ref ** 3 * (self.R.sum(1) + self.emit)
        return {nm: float(self.C[i] / k[i]) if k[i] > 0 else math.inf for i, nm in enumerate(self.names)}

    def eigen(self, T_ref: float = 288.15) -> dict:
        """Eigenvalues of the linearised system C^-1 J at T_ref: stiffness and step limits."""
        A = self.jacobian(np.full(self.n, T_ref)) / self.C[:, None]
        lam = np.linalg.eigvals(A)
        rates = np.sort(-lam.real)
        rates = rates[rates > 0]
        return {"rates_per_s": rates.tolist(), "lambda_max": float(rates[-1]), "lambda_min": float(rates[0]),
                "explicit_limit_s": 2.0 / float(rates[-1]), "slowest_tau_s": 1.0 / float(rates[0]),
                "fastest_tau_s": 1.0 / float(rates[-1]), "stiffness_ratio": float(rates[-1] / rates[0]),
                "all_real": bool(np.all(np.abs(lam.imag) < 1e-12))}

    def vector(self, values: Mapping[str, float] | None, default: float = 0.0) -> np.ndarray:
        """Node vector from a {node: value} mapping (unknown nodes are errors)."""
        v = np.full(self.n, default, float)
        ix = self.idx
        for k, x in (values or {}).items():
            if k not in ix:
                raise NetworkError(f"unknown node {k!r}")
            v[ix[k]] += float(x)
        return v

    # ------------------------------------------------------------------ variants
    def copy_with(self, g_mul: Mapping[str, float] | None = None, rad_mul: Mapping[str, float] | None = None,
                  alpha_mul: Mapping[str, float] | None = None, eps_mul: Mapping[str, float] | None = None,
                  alpha_add: Mapping[str, float] | None = None, all_g: float = 1.0, all_alpha: float = 1.0,
                  all_eps: float = 1.0, stowed: bool = False, heaters: Mapping[str, Heater] | None = None) -> "Network":
        """A copy with multipliers by link label (``"a-b"``) or by surface node.

        ``stowed``: wing surfaces removed and the wing hinge conductors replaced by the
        stowed contact conductance (``stowed_wing_contact_w_per_k`` of tcs.yaml).
        Emittance is capped at 0.99.
        """
        g_mul, rad_mul = g_mul or {}, rad_mul or {}
        alpha_mul, eps_mul, alpha_add = alpha_mul or {}, eps_mul or {}, alpha_add or {}
        cond = [Link(lk.a, lk.b, lk.value * all_g * g_mul.get(lk.label, 1.0)) for lk in self.conductors]
        rad = [Link(lk.a, lk.b, lk.value * rad_mul.get(lk.label, 1.0)) for lk in self.radiative]
        surf = []
        for s in self.surfaces:
            a = s.alpha * all_alpha * alpha_mul.get(s.node, 1.0) + alpha_add.get(s.node, 0.0)
            e = min(0.99, s.eps * all_eps * eps_mul.get(s.node, 1.0))
            surf.append(replace(s, alpha=min(1.0, max(0.0, a)), eps=max(0.0, e)))
        if stowed:
            if self.stowed_contact is None:
                raise NetworkError("stowed: the network has no stowed_wing_contact_w_per_k")
            wing_nodes = {s.node for s in self.surfaces if s.wing}
            surf = [s for s in surf if s.wing is None]
            cond = [Link(lk.a, lk.b, self.stowed_contact) if ({lk.a, lk.b} & wing_nodes) else lk for lk in cond]
        return Network(list(self.names), self.C.copy(), cond, rad, surf,
                       dict(heaters if heaters is not None else self.heaters),
                       None if self.initial is None else self.initial.copy(), self.stowed_contact,
                       self.source)

    def lump(self, groups: Mapping[str, Iterable[str]], drop: Iterable[str] = ()) -> "Network":
        """Merge node groups into single nodes and drop nodes.

        Capacitances add; surfaces move to the merged node; links inside a group vanish;
        parallel links between groups add. Dropped nodes take their links and surfaces with
        them. ``lump({"body": [every non-wing node]}, drop=wings)`` is the single-node
        body model of books/S2 NUMBERS H4.
        """
        drop = set(drop)
        where: dict[str, str] = {}
        for g, members in groups.items():
            for m in members:
                if m not in self.idx:
                    raise NetworkError(f"lump: unknown node {m!r}")
                if m in where:
                    raise NetworkError(f"lump: node {m!r} in two groups")
                where[m] = g
        new_names: list[str] = []
        caps: dict[str, float] = {}
        for nm, c in zip(self.names, self.C):
            if nm in drop:
                continue
            t = where.get(nm, nm)
            if t not in caps:
                new_names.append(t)
                caps[t] = 0.0
            caps[t] += float(c)

        def merge(links):
            acc: dict[tuple[str, str], float] = {}
            for lk in links:
                if lk.a in drop or lk.b in drop:
                    continue
                a, b = where.get(lk.a, lk.a), where.get(lk.b, lk.b)
                if a == b:
                    continue
                key = (a, b) if (a, b) in acc or (b, a) not in acc else (b, a)
                acc[key] = acc.get(key, 0.0) + lk.value
            return [Link(a, b, v) for (a, b), v in acc.items()]

        surf = [replace(s, node=where.get(s.node, s.node)) for s in self.surfaces if s.node not in drop]
        heaters = {k: replace(h, node=where.get(h.node, h.node)) for k, h in self.heaters.items()
                   if h.node not in drop}
        return Network(new_names, np.array([caps[n] for n in new_names]), merge(self.conductors),
                       merge(self.radiative), surf, heaters, None, self.stowed_contact,
                       f"{self.source} (lumped)")

    def summary(self) -> dict:
        return {"nodes": len(self.names), "conductors": len(self.conductors),
                "radiative": len(self.radiative), "surfaces": len(self.surfaces),
                "heaters": sorted(self.heaters), "C_total_J_per_K": float(self.C.sum()),
                "epsA_total_m2": float(self.emit.sum())}


# ---------------------------------------------------------------------- loading
def _coating(s: dict) -> tuple[float, float]:
    if "coatings" in s:
        fr = sum(float(c["fraction"]) for c in s["coatings"])
        if abs(fr - 1.0) > 1e-6:
            raise NetworkError(f"surface on {s['node']}: coating fractions sum to {fr}, not 1")
        a = sum(float(c["fraction"]) * float(c["alpha"]) for c in s["coatings"])
        e = sum(float(c["fraction"]) * float(c["epsilon"]) for c in s["coatings"])
        return a, e
    return float(s["alpha"]), float(s["epsilon"])


def from_spec(spec: Mapping, heaters: Iterable[Heater] = (), source: str = "") -> Network:
    """Network from a ``tcs.yaml``-style ``network:`` mapping."""
    unknown = set(spec) - _SPEC_KEYS
    if unknown:
        raise NetworkError(f"network: unknown keys {sorted(unknown)}")
    names, C, T0 = [], [], []
    for nd in spec["nodes"]:
        extra = set(nd) - {"name", "mass_kg", "cp_j_per_kg_k", "capacitance_j_per_k", "initial_c", "note"}
        if extra:
            raise NetworkError(f"node {nd.get('name')}: unknown keys {sorted(extra)}")
        names.append(str(nd["name"]))
        if "capacitance_j_per_k" in nd:
            C.append(float(nd["capacitance_j_per_k"]))
        else:
            C.append(float(nd["mass_kg"]) * float(nd["cp_j_per_kg_k"]))
        T0.append(float(nd.get("initial_c", 15.0)) + K0)
    cond = [Link(str(c["a"]), str(c["b"]), float(c["g_w_per_k"])) for c in spec.get("conductors", []) or []]
    rad = [Link(str(r["a"]), str(r["b"]), float(r["ea_m2"])) for r in spec.get("radiative", []) or []]
    surf = []
    for s in spec.get("surfaces", []) or []:
        a, e = _coating(s)
        surf.append(Surface(str(s["node"]), float(s["area_m2"]), a, e,
                            tuple(float(x) for x in s["normal"]) if "normal" in s else None,
                            s.get("wing"), s.get("side", "front"), s.get("array_face")))
        if surf[-1].normal is None and surf[-1].wing is None:
            raise NetworkError(f"surface on {s['node']}: give a normal or a wing")
    return Network(names, np.array(C), cond, rad, surf, {h.name: h for h in heaters}, np.array(T0),
                   spec.get("stowed_wing_contact_w_per_k"), source)


def heaters_from_tcs(tcs: Mapping, names: Iterable[str] | None = None) -> list[Heater]:
    """Thermostat heaters from tcs.yaml ``heaters:`` and ``network.heater_nodes``."""
    hn = (tcs.get("network", {}) or {}).get("heater_nodes", {}) or {}
    out = []
    for h in tcs.get("heaters", []) or []:
        if names is not None and h["name"] not in set(names):
            continue
        out.append(Heater(h["name"], hn.get(h["name"], h["name"]), float(h["power_w"]),
                          float(h["on_temp_c"]) + K0, float(h["off_temp_c"]) + K0))
    return out


def from_eosat1(cfg=None, heaters: Iterable[str] | None = ("battery", "obc")) -> Network:
    """The EOSAT-1 network from ``sim/configs/eosat1/subsystems/tcs.yaml`` (read-only)."""
    if cfg is None:
        from c2o_core import eosat1
        cfg = eosat1.load()
    tcs = cfg.raw("subsystems/tcs.yaml")
    src = str(cfg.tcs_network.sources["network"])
    return from_spec(tcs["network"], heaters_from_tcs(tcs, heaters), source=src)


S2_NETWORK_FILE = Path(__file__).resolve().parents[2] / "examples" / "eosat1" / "networks" / "s2_tcs_network.yaml"


def s2_network(heaters: Iterable[str] | None = ("battery", "obc")) -> Network:
    """The EOSAT-1 network books/S2 was computed with (tcs.yaml before the iodine thruster).

    The live ``tcs.yaml`` changed its propulsion nodes and links on 2026-12-04; the S2 cases,
    benchmarks and tests read this frozen copy until S2 is revised. :func:`from_eosat1` reads the
    live file.
    """
    import yaml
    doc = yaml.safe_load(S2_NETWORK_FILE.read_text(encoding="utf-8"))
    return from_spec(doc["network"], heaters_from_tcs(doc, heaters), source=str(doc.get("source", S2_NETWORK_FILE)))


__all__ = ["SIGMA", "K0", "Surface", "Link", "Heater", "Network", "NetworkError", "from_spec",
           "heaters_from_tcs", "from_eosat1", "s2_network"]
