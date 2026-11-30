"""ML logistic fit of a threshold curve (shared by the ch17 simulations)."""
import numpy as np
from scipy.optimize import minimize
X = np.arange(3.5, 6.51, 0.5)
def fit_x50(k, n, x=X):
    k = np.asarray(k, float); n = np.broadcast_to(np.asarray(n, float), k.shape)
    def nll(t):
        P = 1 / (1 + np.exp(-(x - t[0]) / np.exp(t[1]))); P = np.clip(P, 1e-12, 1 - 1e-12)
        return -np.sum(k * np.log(P) + (n - k) * np.log(1 - P))
    return minimize(nll, [5.0, np.log(0.7)], method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-8)).x[0]
