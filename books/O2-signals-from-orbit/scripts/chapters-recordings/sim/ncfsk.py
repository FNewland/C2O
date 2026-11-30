import numpy as np
from scipy.special import i0e, comb
from scipy.integrate import quad


def ps_sum(g, M=4):
    return sum((-1) ** (k + 1) * comb(M - 1, k) / (k + 1) * np.exp(-k / (k + 1) * g) for k in range(1, M))


def lnI0_exact(a):
    return np.log(i0e(a)) + a


def lnI0_short(a):
    return np.where(a > 30, a - 0.5 * np.log(2 * np.pi * np.maximum(a, 1e-300)), np.log(i0e(a)) + a)


def ps_int(g, M=4, short=False, form="1-pc"):
    lnI = lnI0_short if short else lnI0_exact
    f = lambda x: np.exp(-(x + g) + lnI(2 * np.sqrt(g * x)))
    lo, hi = max(0.0, g - 40 * np.sqrt(g + 1) - 10), g + 40 * np.sqrt(g + 1) + 60
    if form == "1-pc":
        pc = quad(lambda x: f(x) * (1 - np.exp(-x)) ** (M - 1), lo, hi, limit=500, epsabs=1e-14, epsrel=1e-12, points=[g])[0]
        return 1 - pc
    pe = quad(lambda x: f(x) * (1 - (1 - np.exp(-x)) ** (M - 1)), lo, hi, limit=500, epsabs=1e-16, epsrel=1e-12, points=[g])[0]
    return pe
