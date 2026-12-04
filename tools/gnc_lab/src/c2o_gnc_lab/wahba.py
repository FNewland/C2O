"""Attitude from vector observations (books/S4 Chapter 7).

Wahba's problem: find the attitude matrix A minimising
``L(A) = 1/2 sum_i w_i |b_i - A r_i|^2`` for body observations ``b_i`` of reference
directions ``r_i`` (unit vectors) with weights ``w_i = 1/sigma_i^2``.

Solvers (each returns a scalar-last quaternion, see :mod:`quat`):

* ``triad``     two vectors, the first one trusted fully (Black 1964 / Shuster and Oh 1981)
* ``q_method``  Davenport's eigenvector of the 4x4 K matrix (optimal)
* ``quest``     Shuster's QUEST: Newton-Raphson on the characteristic equation, then the
                Rodrigues vector (optimal to the Newton tolerance)
* ``svd_method`` Markley's SVD of the attitude profile matrix B (optimal)

Covariance and statistics:

* ``covariance``       Fisher information form P = [sum w_i (I - b_i b_i^T)]^-1 in body axes,
                       the QUEST measurement model (Markley and Mortari 2000, Eq. 33); checked
                       against their star-tracker scenario (benchmark ``markley_mortari_2000_*``)
* ``triad_covariance`` Shuster and Oh's TRIAD covariance (books/S4 Table 7.1)
* ``average``          quaternion averaging by the eigenvector method (Markley et al. 2007)
"""
from __future__ import annotations

import math

import numpy as np

from . import quat as Q


def _unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _prep(b_list, r_list, weights=None):
    b = np.array([_unit(x) for x in b_list])
    r = np.array([_unit(x) for x in r_list])
    if b.shape != r.shape or b.shape[1] != 3:
        raise ValueError("b and r must be lists of 3-vectors of the same length")
    w = np.ones(len(b)) if weights is None else np.asarray(weights, float)
    if len(w) != len(b):
        raise ValueError("one weight per observation")
    return b, r, w


def profile_matrix(b_list, r_list, weights=None) -> np.ndarray:
    """Attitude profile matrix B = sum w_i b_i r_i^T."""
    b, r, w = _prep(b_list, r_list, weights)
    return (w[:, None, None] * b[:, :, None] * r[:, None, :]).sum(axis=0)


def k_matrix(B: np.ndarray) -> np.ndarray:
    """Davenport's K matrix (scalar-last ordering)."""
    S = B + B.T
    s = np.trace(B)
    z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
    K = np.zeros((4, 4))
    K[:3, :3] = S - s * np.eye(3)
    K[:3, 3] = z
    K[3, :3] = z
    K[3, 3] = s
    return K


def loss(q, b_list, r_list, weights=None) -> float:
    """Wahba's loss L(A) = 1/2 sum w_i |b_i - A r_i|^2."""
    b, r, w = _prep(b_list, r_list, weights)
    A = Q.dcm(q)
    return 0.5 * float(sum(wi * np.sum((bi - A @ ri) ** 2) for bi, ri, wi in zip(b, r, w)))


def triad(b1, b2, r1, r2) -> np.ndarray:
    """TRIAD: the first pair is matched exactly, the second fixes the rotation about it."""
    b1, b2, r1, r2 = (_unit(x) for x in (b1, b2, r1, r2))
    tb2 = _unit(np.cross(b1, b2))
    tr2 = _unit(np.cross(r1, r2))
    Mb = np.column_stack([b1, tb2, np.cross(b1, tb2)])
    Mr = np.column_stack([r1, tr2, np.cross(r1, tr2)])
    return Q.from_dcm(Mb @ Mr.T)


def q_method(b_list, r_list, weights=None) -> np.ndarray:
    """Davenport's q-method: eigenvector of K for the largest eigenvalue."""
    K = k_matrix(profile_matrix(b_list, r_list, weights))
    vals, vecs = np.linalg.eigh(K)
    return Q.normalize(vecs[:, int(np.argmax(vals))])


def quest(b_list, r_list, weights=None, tol: float = 1e-12, max_iter: int = 20) -> np.ndarray:
    """Shuster's QUEST (with sequential rotations when the rotation angle is near 180 deg)."""
    b, r, w = _prep(b_list, r_list, weights)
    best = None
    # sequential rotations: try the identity and the three 180-deg rotations of the reference
    for k in range(4):
        rot = np.eye(3)
        if k:
            rot = -np.eye(3)
            rot[k - 1, k - 1] = 1.0
        rr = r @ rot.T
        B = profile_matrix(b, rr, w)
        S = B + B.T
        s = np.trace(B)
        z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
        kappa = 0.5 * (np.trace(S) ** 2 - np.trace(S @ S))      # trace of adj(S)
        delta = np.linalg.det(S)
        a = s * s - kappa
        bq = -(s * s + z @ z)
        c = delta + z @ S @ z
        d = z @ S @ S @ z
        lam = float(w.sum())
        for _ in range(max_iter):
            f = (lam * lam - a) * (lam * lam + bq) - c * lam + c * s - d
            fp = 2 * lam * (2 * lam * lam - a + bq) - c
            step = f / fp
            lam -= step
            if abs(step) < tol * max(1.0, lam):
                break
        M = (lam + s) * np.eye(3) - S
        if abs(np.linalg.det(M)) < 1e-12 * max(1.0, lam) ** 3:
            continue
        g = np.linalg.solve(M, z)                      # Rodrigues (Gibbs) vector
        q = Q.normalize(np.concatenate([g, [1.0]]))
        qrot = Q.from_dcm(rot)
        q = Q.normalize(Q.qmul(q, qrot))
        best = q
        break
    if best is None:
        return q_method(b, r, w)
    return best


def svd_method(b_list, r_list, weights=None) -> np.ndarray:
    """Markley's SVD solution A = U diag(1, 1, det U det V) V^T of B = U S V^T."""
    B = profile_matrix(b_list, r_list, weights)
    U, _, Vt = np.linalg.svd(B)
    d = np.linalg.det(U) * np.linalg.det(Vt)
    A = U @ np.diag([1.0, 1.0, d]) @ Vt
    return Q.from_dcm(A)


SOLVERS = {"q_method": q_method, "quest": quest, "svd": svd_method}


def covariance(b_list, sigmas) -> np.ndarray:
    """Attitude-error covariance in body axes, P = [sum (I - b b^T)/sigma^2]^-1 (rad^2)."""
    F = np.zeros((3, 3))
    for bi, si in zip(b_list, np.broadcast_to(np.asarray(sigmas, float), (len(b_list),))):
        bi = _unit(bi)
        F += (np.eye(3) - np.outer(bi, bi)) / si ** 2
    return np.linalg.inv(F)


def triad_covariance(b1, b2, sigma1: float, sigma2: float) -> np.ndarray:
    """Shuster and Oh's TRIAD covariance in body axes, first vector trusted (rad^2).

    In the frame (b1, b1 x b2, b1 x (b1 x b2)) with th the separation angle:
    variance about b1 = (s1^2 cos^2 th + s2^2) / sin^2 th, the two other axes s1^2
    (books/S4 Table 7.1: limiting case th = 90 deg gives diag(s2^2, s1^2, s1^2)).
    """
    b1, b2 = _unit(b1), _unit(b2)
    c = float(b1 @ b2)
    s2_ = 1.0 - c * c
    if s2_ < 1e-12:
        raise ValueError("TRIAD needs two non-parallel vectors")
    e1 = b1
    e2 = _unit(np.cross(b1, b2))
    e3 = np.cross(e1, e2)
    var_about_b1 = (sigma1 ** 2 * c * c + sigma2 ** 2) / s2_
    E = np.column_stack([e1, e2, e3])
    return E @ np.diag([var_about_b1, sigma1 ** 2, sigma1 ** 2]) @ E.T


def average(quats, weights=None) -> np.ndarray:
    """Weighted quaternion average: eigenvector of sum w_i q_i q_i^T (Markley et al. 2007)."""
    qs = np.array([Q.normalize(q) for q in quats])
    w = np.ones(len(qs)) if weights is None else np.asarray(weights, float)
    M = (w[:, None, None] * qs[:, :, None] * qs[:, None, :]).sum(axis=0)
    vals, vecs = np.linalg.eigh(M)
    return Q.normalize(vecs[:, int(np.argmax(vals))])


def monte_carlo(b_list, sigmas, n: int, seed: int, solver: str = "q_method",
                noise_on: str = "reference") -> dict:
    """Monte Carlo of an estimator with Gaussian noise of ``sigmas`` rad per axis.

    The body observation directions ``b_list`` are fixed (for example the stars in a tracker
    field of view); each case draws a uniformly random attitude A and sets the reference
    vectors to A^T b. ``noise_on='reference'`` adds the noise to the reference vectors and
    renormalises them (the procedure of Markley and Mortari 2000, so the body directions keep
    their geometry); ``'body'`` adds it to the body vectors. Returns the RSS (root mean square
    over the cases) and maximum of each body-axis error component, the RSS of the two
    components across the first vector (``rss_cross_rad``), the loss statistics and the
    predicted covariance.
    """
    rng = np.random.default_rng(seed)
    b0 = np.array([_unit(x) for x in b_list])
    sig = np.broadcast_to(np.asarray(sigmas, float), (len(b0),))
    w = 1.0 / sig ** 2
    fn = SOLVERS[solver]
    errs, losses = [], []
    for _ in range(n):
        qt = Q.random_quaternion(rng)
        A = Q.dcm(qt)
        r = b0 @ A                               # rows A^T b_i
        b = b0.copy()
        if noise_on == "reference":
            r = np.array([_unit(ri + rng.normal(0.0, si, 3)) for ri, si in zip(r, sig)])
        else:
            b = np.array([_unit(bi + rng.normal(0.0, si, 3)) for bi, si in zip(b, sig)])
        qe = fn(b, r, w)
        errs.append(Q.error(qt, qe))
        losses.append(loss(qe, b, r, w))
    e = np.array(errs)
    P = covariance(b0, sig)
    rss = np.sqrt(np.mean(e ** 2, axis=0))
    return {"n": n, "seed": seed, "solver": solver,
            "rss_axis_rad": rss.tolist(),
            "rss_cross_rad": float(math.sqrt(rss[1] ** 2 + rss[2] ** 2)),
            "max_axis_rad": np.abs(e).max(axis=0).tolist(),
            "loss_min": float(min(losses)), "loss_max": float(max(losses)),
            "loss_mean": float(np.mean(losses)),
            "predicted_sigma_rad": np.sqrt(np.diag(P)).tolist(), "errors": e}


def triad_error_mc(b1, b2, sigma1: float, sigma2: float, n: int, seed: int) -> np.ndarray:
    """Sample covariance of TRIAD errors (body noise on both vectors), rad^2."""
    rng = np.random.default_rng(seed)
    b1, b2 = _unit(b1), _unit(b2)
    out = np.zeros((n, 3))
    for k in range(n):
        m1 = _unit(b1 + rng.normal(0, sigma1, 3))
        m2 = _unit(b2 + rng.normal(0, sigma2, 3))
        q = triad(m1, m2, b1, b2)            # truth: identity
        out[k] = -Q.rotvec(q)
    return np.cov(out.T)


def separation_deg(v1, v2) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, float(_unit(v1) @ _unit(v2))))))
