import numpy as np
from scipy.special import erfc
Q = lambda x: 0.5 * erfc(x / np.sqrt(2))
SPS = 8


def gauss_pulse(BT, sps=SPS, L=4):
    t = (np.arange(L * sps) + 0.5) / sps - L / 2      # freq pulse g sampled, centred
    sig = np.sqrt(np.log(2)) / (2 * np.pi * BT)
    # rect(T) convolved with gaussian: g(t) = [Q((t-0.5)/sig) - Q((t+0.5)/sig)] / (2T)
    g = (Q((t - 0.5) / sig) - Q((t + 0.5) / sig)) / 2
    g /= g.sum() * 2 / 1.0      # area 1/2 in symbol units: sum(g)/sps*... normalise so sum = 1/2*sps? handled below
    return g


def modulate(a, BT, sps=SPS, L=4, h=0.5):
    t = (np.arange(L * sps) + 0.5) / sps - L / 2
    sig = np.sqrt(np.log(2)) / (2 * np.pi * BT)
    g = Q((t - 0.5) / sig) - Q((t + 0.5) / sig)
    g = g / g.sum()                                   # unit area per symbol (in samples)
    up = np.zeros(len(a) * sps); up[::sps] = a
    fr = np.convolve(up, g)[:len(up) + len(g) - 1]
    phase = np.pi * h * np.cumsum(fr)
    return np.exp(1j * phase), g, L


def laurent_c0(g, L, sps=SPS, h=0.5):
    q = np.cumsum(g) * 0.5                            # q(t): 0 -> 1/2 over L symbols (samples)
    q = np.r_[0.0, q]                                  # q at sample boundaries, length L*sps+1
    n = 2 * L * sps
    psi = np.zeros(n + 1)
    for i in range(n + 1):
        if i <= L * sps:
            psi[i] = 2 * np.pi * h * q[i]
        else:
            psi[i] = np.pi * h - 2 * np.pi * h * q[i - L * sps]
    c = np.sin(psi) / np.sin(np.pi * h)
    C0 = np.ones((L + 1) * sps + 1)
    for i in range(L):
        seg = np.zeros((L + 1) * sps + 1)
        idx = np.arange((L + 1) * sps + 1) + i * sps
        ok = idx <= n
        seg[ok] = c[idx[ok]]
        C0 *= seg
    return C0
