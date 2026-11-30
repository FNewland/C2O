"""K=7 r=1/2 (171,133) convolutional code, numba soft/hard Viterbi, BER simulation in AWGN (BPSK)."""
import numpy as np, numba as nb

G = (0o171, 0o133)
NS = 64


def tables():
    nxt = np.zeros((NS, 2), np.int64); out = np.zeros((NS, 2, 2), np.int64)
    for s in range(NS):
        for u in range(2):
            reg = (u << 6) | s          # newest bit at position 6
            for k, g in enumerate(G):
                v = bin(reg & int('{:07b}'.format(g)[::-1], 2)).count('1') & 1 if False else 0
            # standard: register bits r0 (current) .. r6 (oldest); g taps MSB = current
            bits = [(reg >> (6 - i)) & 1 for i in range(7)]   # bits[0] = current input? (see below)
            nxt[s, u] = ((s >> 1) | (u << 5))
    return nxt


def encoder_tables():
    # state = last 6 inputs, bit5 = most recent
    nxt = np.zeros((NS, 2), np.int64); outb = np.zeros((NS, 2, 2), np.int64)
    for s in range(NS):
        for u in range(2):
            window = [u] + [(s >> (5 - i)) & 1 for i in range(6)]   # u[n], u[n-1], ..., u[n-6]
            for k, g in enumerate(G):
                taps = [(g >> (6 - i)) & 1 for i in range(7)]       # MSB multiplies u[n]
                outb[s, u, k] = sum(t & w for t, w in zip(taps, window)) & 1
            nxt[s, u] = (u << 5) | (s >> 1)
    return nxt, outb


NXT, OUTB = encoder_tables()


@nb.njit(cache=True)
def encode(u, nxt, outb):
    n = u.size; c = np.empty(2 * n, np.int8); s = 0
    for i in range(n):
        c[2 * i] = outb[s, u[i], 0]; c[2 * i + 1] = outb[s, u[i], 1]; s = nxt[s, u[i]]
    return c


@nb.njit(cache=True)
def viterbi(r, nxt, outb, nbits):
    # r: branch "reward" inputs per coded bit: larger means bit=0 more likely (soft: y; hard: +1/-1)
    INF = 1e30
    m = np.full(64, -INF); m[0] = 0.0
    surv = np.empty((nbits, 64), np.int8); prev = np.empty((nbits, 64), np.int8)
    for t in range(nbits):
        nm = np.full(64, -INF)
        r0 = r[2 * t]; r1 = r[2 * t + 1]
        for s in range(64):
            if m[s] == -INF:
                continue
            for u in range(2):
                ns = nxt[s, u]
                val = m[s] + (r0 if outb[s, u, 0] == 0 else -r0) + (r1 if outb[s, u, 1] == 0 else -r1)
                if val > nm[ns]:
                    nm[ns] = val; surv[t, ns] = s; prev[t, ns] = u
        m = nm
    # terminated: end in state 0
    s = 0; out = np.empty(nbits, np.int8)
    for t in range(nbits - 1, -1, -1):
        out[t] = prev[t, s]; s = surv[t, s]
    return out


@nb.njit(cache=True)
def run_point(ebn0_db, nframes, kinfo, soft, seed, nxt, outb):
    np.random.seed(seed)
    R = 0.5; esn0 = 10 ** (ebn0_db / 10) * R; sigma = np.sqrt(1 / (2 * esn0))
    berr = 0; byte_err = 0; nbytes = 0
    n = kinfo + 6
    for f in range(nframes):
        u = np.zeros(n, np.int64)
        for i in range(kinfo):
            u[i] = 1 if np.random.random() < 0.5 else 0
        c = encode(u, nxt, outb)
        r = np.empty(2 * n)
        for i in range(2 * n):
            y = (1.0 - 2.0 * c[i]) + sigma * np.random.standard_normal()
            r[i] = y if soft else (1.0 if y > 0 else -1.0)
        d = viterbi(r, nxt, outb, n)
        for i in range(kinfo):
            if d[i] != u[i]:
                berr += 1
        for b in range(kinfo // 8):
            bad = 0
            for i in range(8):
                if d[8 * b + i] != u[8 * b + i]:
                    bad = 1
            byte_err += bad; nbytes += 1
    return berr, byte_err, nbytes
