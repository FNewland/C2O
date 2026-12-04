"""Reaction-wheel arrays: momentum and torque envelopes, desaturation trigger and interval.

A wheel array is a 3 x N matrix ``A`` whose columns are the wheel spin axes in body
axes. With every wheel limited to |h_i| <= cap, the reachable body momentum is the
zonotope {A w : |w_i| <= cap}. Two routes give the envelope along a direction d:

* :func:`envelope` - linear programme max t s.t. A w = t d, |w_i| <= cap (scipy HiGHS);
* :func:`envelope_exact` - the zonotope's facets: env(d) = min over facet normals u with
  u.d > 0 of cap sum_i |u.a_i| / (u.d). For a 3-D zonotope the facet normals are the
  cross products of pairs of generators, so the result is exact.

The inscribed radius (worst direction) is min over facet normals of cap sum |u.a_i|.

The desaturation trigger of the EOSAT-1 simulator watches the most-loaded wheel
(pseudo-inverse allocation plus the null-space bias); :func:`trigger_momentum`
reproduces that rule.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

import numpy as np

RPM = 2 * math.pi / 60.0


def pyramid(elevation_rad: float, azimuths_rad=(math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4,
                                                7 * math.pi / 4)) -> np.ndarray:
    """Spin axes (3 x N) of a pyramid: azimuth in the body XY plane, elevation towards +Z."""
    ce, se = math.cos(elevation_rad), math.sin(elevation_rad)
    return np.array([[ce * math.cos(a), ce * math.sin(a), se] for a in azimuths_rad]).T


def axes_from_list(vectors) -> np.ndarray:
    A = np.asarray(vectors, float).T
    return A / np.linalg.norm(A, axis=0)


def wheel_capacity(rotor_inertia: float, max_speed_rad_s: float) -> float:
    """Momentum capacity h = I_w omega_max, N m s."""
    return rotor_inertia * max_speed_rad_s


def _unit(d) -> np.ndarray:
    d = np.asarray(d, float)
    return d / np.linalg.norm(d)


def envelope(A: np.ndarray, cap: float, d) -> float:
    """Largest |H| reachable along direction d (linear programme)."""
    from scipy.optimize import linprog
    d = _unit(d)
    n = A.shape[1]
    c = np.zeros(n + 1)
    c[-1] = -1.0
    res = linprog(c, A_eq=np.hstack([A, -d.reshape(3, 1)]), b_eq=np.zeros(3),
                  bounds=[(-cap, cap)] * n + [(0, None)], method="highs")
    if not res.success:  # pragma: no cover
        raise RuntimeError(res.message)
    return float(res.x[-1])


def facet_normals(A: np.ndarray) -> np.ndarray:
    """Unit facet normals (both signs) of the zonotope spanned by the columns of A."""
    ns = []
    for i, j in itertools.combinations(range(A.shape[1]), 2):
        u = np.cross(A[:, i], A[:, j])
        nu = np.linalg.norm(u)
        if nu > 1e-12:
            ns += [u / nu, -u / nu]
    return np.array(ns)


def envelope_exact(A: np.ndarray, cap: float, d) -> float:
    """Envelope along d from the facets (second route to :func:`envelope`)."""
    d = _unit(d)
    best = math.inf
    for u in facet_normals(A):
        ud = float(u @ d)
        if ud > 1e-12:
            best = min(best, cap * float(np.sum(np.abs(u @ A))) / ud)
    return best


def inscribed(A: np.ndarray, cap: float) -> tuple[float, np.ndarray]:
    """Worst-direction envelope (inscribed sphere radius) and its direction (exact)."""
    N = facet_normals(A)
    vals = cap * np.sum(np.abs(N @ A), axis=1)
    k = int(np.argmin(vals))
    return float(vals[k]), N[k]


def sphere_directions(n: int = 2000) -> np.ndarray:
    """Deterministic Fibonacci sphere (no random seed, TOOL_MAP principle 12)."""
    k = np.arange(n) + 0.5
    z = 1 - 2 * k / n
    phi = math.pi * (1 + 5 ** 0.5) * k
    s = np.sqrt(1 - z * z)
    return np.stack([s * np.cos(phi), s * np.sin(phi), z], axis=1)


def null_vector(A: np.ndarray) -> np.ndarray:
    """Unit null-space vector of a 3 x 4 array (wheel speeds that store no body momentum)."""
    _, _, vt = np.linalg.svd(A)
    v = vt[-1]
    return v / np.abs(v).max() * (1 if v[0] >= 0 else -1)


def trigger_momentum(A: np.ndarray, cap: float, d, frac: float = 0.7,
                     bias: np.ndarray | None = None) -> float:
    """Body momentum along d at which the most-loaded wheel reaches ``frac`` x cap.

    Wheel momentum = bias - t pinv(A) d (pseudo-inverse allocation; the wheels absorb -H).
    The smaller of the two signs of d is returned. Bisection on t.
    """
    d = _unit(d)
    w1 = np.linalg.pinv(A) @ d
    hb = np.zeros(A.shape[1]) if bias is None else np.asarray(bias, float)
    if np.max(np.abs(hb)) > frac * cap:
        return 0.0
    ts = []
    for sgn in (1.0, -1.0):
        lo, hi = 0.0, 10.0 * cap * A.shape[1]
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if np.max(np.abs(hb + sgn * mid * w1)) <= frac * cap:
                lo = mid
            else:
                hi = mid
        ts.append(lo)
    return min(ts)


def trigger_momentum_exact(A: np.ndarray, cap: float, d, frac: float = 0.7,
                           bias: np.ndarray | None = None) -> float:
    """Closed form of :func:`trigger_momentum`: min over wheels and signs of (frac cap - s b_i)/|w_i|."""
    d = _unit(d)
    w1 = np.linalg.pinv(A) @ d
    hb = np.zeros(A.shape[1]) if bias is None else np.asarray(bias, float)
    best = math.inf
    for sgn in (1.0, -1.0):
        t = math.inf
        for wi, bi in zip(w1, hb):
            a = sgn * wi
            if abs(a) < 1e-15:
                continue
            t = min(t, (frac * cap - bi) / a if a > 0 else (frac * cap + bi) / (-a))
        best = min(best, t)
    return best


def worst_trigger(A: np.ndarray, cap: float, frac: float = 0.7, bias=None, n: int = 4000
                  ) -> tuple[float, np.ndarray]:
    """Smallest trigger momentum over a sphere of directions."""
    dirs = sphere_directions(n)
    vals = np.array([trigger_momentum_exact(A, cap, d, frac, bias) for d in dirs])
    k = int(np.argmin(vals))
    return float(vals[k]), dirs[k]


def subsets(A: np.ndarray, cap: float, keep: int = 3) -> list[dict]:
    """Condition number and axis envelopes of each subset of ``keep`` wheels."""
    out = []
    for idx in itertools.combinations(range(A.shape[1]), keep):
        As = A[:, idx]
        out.append({"wheels": [i + 1 for i in idx], "condition": float(np.linalg.cond(As)),
                    "singular_values": [float(x) for x in np.linalg.svd(As, compute_uv=False)],
                    "envelope_xyz_Nms": [envelope_exact(As, cap, e) for e in np.eye(3)],
                    "inscribed_Nms": inscribed(As, cap)[0]})
    return out


def orbits_to_threshold(threshold: float, accumulation_per_orbit: float) -> float:
    """Number of orbits a constant secular growth takes to reach ``threshold``."""
    return threshold / accumulation_per_orbit if accumulation_per_orbit > 0 else math.inf


@dataclass
class WheelArray:
    A: np.ndarray
    cap: float           # N m s per wheel
    torque_max: float    # N m per wheel
    bias: np.ndarray | None = None

    def summary(self, frac: float = 0.7) -> dict:
        ex = [envelope_exact(self.A, self.cap, e) for e in np.eye(3)]
        tq = [envelope_exact(self.A, self.torque_max, e) for e in np.eye(3)]
        ins, ins_dir = inscribed(self.A, self.cap)
        trig = [trigger_momentum_exact(self.A, self.cap, e, frac, self.bias) for e in np.eye(3)]
        wt, wt_dir = worst_trigger(self.A, self.cap, frac, self.bias)
        sv = np.linalg.svd(self.A, compute_uv=False)
        return {"capacity_per_wheel_Nms": self.cap, "envelope_xyz_Nms": ex, "torque_xyz_Nm": tq,
                "inscribed_Nms": ins, "inscribed_direction": [float(x) for x in ins_dir],
                "trigger_fraction": frac, "trigger_xyz_Nms": trig, "trigger_worst_Nms": wt,
                "trigger_worst_direction": [float(x) for x in wt_dir],
                "singular_values": [float(x) for x in sv], "condition": float(sv[0] / sv[-1])}


__all__ = ["pyramid", "axes_from_list", "wheel_capacity", "envelope", "envelope_exact", "inscribed",
           "facet_normals", "trigger_momentum", "trigger_momentum_exact", "worst_trigger", "subsets",
           "orbits_to_threshold", "null_vector", "WheelArray", "sphere_directions", "RPM"]
