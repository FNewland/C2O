"""Attitude-independent magnetometer calibration (books/S4 Worked Example 5.1).

Measurement model: ``B_meas = D B_body + b + noise`` with hard-iron bias b and, optionally, a
diagonal scale-factor matrix D = diag(1 + s). The field magnitude |B_body| = |B_ref| is known
from the field model at the spacecraft position, so the residual

    z_k = |D^-1 (B_meas,k - b)|^2 - |B_ref,k|^2

does not depend on the attitude. The solution is a linear first guess (the centred
algebraic form of Alonso and Shuster's TWOSTEP for the bias) followed by Gauss-Newton on z
with weights 1 / (2 |B_ref| sigma)^2. The covariance is (J^T W J)^-1.

The tests check the covariance against the scatter of seeded Monte Carlo solutions (the
independent route) and reproduce the observability pattern of WE5.1 (the Y bias is poorly
observed over one nadir orbit because the body Y field stays small).
"""
from __future__ import annotations

import numpy as np


def _linear_bias(Bm: np.ndarray, Br: np.ndarray) -> np.ndarray:
    z = np.sum(Bm ** 2, axis=1) - Br ** 2
    A = np.hstack([2.0 * Bm, -np.ones((len(z), 1))])
    x, *_ = np.linalg.lstsq(A, z, rcond=None)
    return x[:3]


def calibrate(B_meas, B_ref_norm, sigma: float, scale: bool = False, iterations: int = 15) -> dict:
    """Estimate the bias (and diagonal scale factors when ``scale``) in the units of the input.

    ``B_meas`` (N, 3) body measurements, ``B_ref_norm`` (N,) model field magnitudes,
    ``sigma`` per-axis measurement noise (same unit). Returns bias, scale, 1-sigma, the
    covariance, the post-fit residual RMS and the normalised residual (should be about 1).
    """
    Bm = np.asarray(B_meas, float)
    Br = np.asarray(B_ref_norm, float)
    b = _linear_bias(Bm, Br)
    s = np.zeros(3)
    npar = 6 if scale else 3
    W = 1.0 / (2.0 * Br * sigma) ** 2
    for _ in range(iterations):
        d = (Bm - b) / (1.0 + s)
        res = np.sum(d * d, axis=1) - Br ** 2
        Jb = -2.0 * d / (1.0 + s)
        J = Jb if not scale else np.hstack([Jb, -2.0 * d * d / (1.0 + s)])
        JTW = J.T * W
        N = JTW @ J
        dx = np.linalg.solve(N, -JTW @ res)
        b = b + dx[:3]
        if scale:
            s = s + dx[3:]
        if np.max(np.abs(dx[:3])) < 1e-9 * max(1.0, np.max(np.abs(b))):
            break
    d = (Bm - b) / (1.0 + s)
    res = np.sum(d * d, axis=1) - Br ** 2
    P = np.linalg.inv(N)
    chi2 = float(np.sum(res * res * W))
    return {"bias": b, "scale": s if scale else None, "sigma": np.sqrt(np.diag(P))[:npar],
            "covariance": P, "residual_rms": float(np.sqrt(np.mean(res ** 2))),
            "normalised_rms": float(np.sqrt(chi2 / max(1, len(res) - npar))), "n": int(len(res))}


def simulate(B_body, bias, sigma: float, seed: int, scale=None):
    """Seeded synthetic measurements ``D B_body + bias + N(0, sigma)``."""
    rng = np.random.default_rng(seed)
    Bb = np.asarray(B_body, float)
    D = 1.0 + (np.zeros(3) if scale is None else np.asarray(scale, float))
    return Bb * D + np.asarray(bias, float) + rng.normal(0.0, sigma, Bb.shape)
