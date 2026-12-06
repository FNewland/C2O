#!/usr/bin/env python3
"""V1 Chapter 3 -- model philosophy and EOSAT-1 test levels.

    python3 books/V1-assembly-integration-test/analysis/ch03_test_levels.py

`tools/testlevels/` (TOOL_MAP T5) is not built yet; the functions below are
the prototype it will grow from (they repeat, and extend, those of
00_baseline_check.py, whose results H1-H4 they must reproduce exactly).

Sections
  A  random vibration: GEVS, SpaceX MPE, MPE + 3 dB, envelope, benchmarks
  B  P95/50 from a small sample (normal tolerance factor, 50 % confidence)
  C  time-level equivalence (fatigue exponent, illustrative)
  D  sine and quasi-static
  E  thermal-vacuum temperatures by the GEVS and ECSS routes
  F  model philosophy weighted trade with weight sensitivity
Dependencies: numpy, scipy, PyYAML.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from scipy import stats

G0 = 9.80665

# ---------------------------------------------------------------- A random
def slope_profile(f_lo, f_a, p_flat, f_b, f_hi, db_up, db_dn):
    n_up = db_up / (10 * math.log10(2))
    n_dn = db_dn / (10 * math.log10(2))
    return [(f_lo, p_flat * (f_lo / f_a) ** n_up), (f_a, p_flat), (f_b, p_flat),
            (f_hi, p_flat * (f_hi / f_b) ** n_dn)]


def grms(bp):
    """Exact integral of a log-log piecewise-linear ASD."""
    tot = 0.0
    for (f1, p1), (f2, p2) in zip(bp[:-1], bp[1:]):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        tot += p1 * f1 * math.log(f2 / f1) if abs(n + 1) < 1e-12 else \
            p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1)
    return math.sqrt(tot)


def asd_at(bp, f):
    fs = np.array([b[0] for b in bp]); ps = np.array([b[1] for b in bp])
    return np.exp(np.interp(np.log(f), np.log(fs), np.log(ps)))


GEVS_WM = slope_profile(20, 80, 0.04, 500, 2000, 3.0, -3.0)      # GEVS Table 2.4-4
GEVS_Q = slope_profile(20, 50, 0.16, 800, 2000, 6.0, -6.0)       # GEVS Table 2.4-3 qual
GEVS_A = slope_profile(20, 50, 0.08, 800, 2000, 6.0, -6.0)       # GEVS Table 2.4-3 acc
SPX_MPE = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]  # RPUG v11 T4-6


def envelope(f):
    return np.maximum(2.0 * asd_at(SPX_MPE, f), asd_at(GEVS_WM, f))


def grms_fn(fn, f1=20.0, f2=2000.0, n=200_001):
    f = np.geomspace(f1, f2, n)
    return math.sqrt(np.trapezoid(fn(f), f))


def part_a():
    print("== A random ==")
    out = {}
    out["wm"] = grms(GEVS_WM); out["q"] = grms(GEVS_Q); out["a"] = grms(GEVS_A)
    out["mpe"] = grms(SPX_MPE); out["mpe3"] = out["mpe"] * math.sqrt(2)
    out["env"] = grms_fn(envelope)
    out["d1"] = out["wm"] * math.sqrt(2)
    for k, pub in (("wm", 6.8), ("q", 14.1), ("a", 10.0), ("mpe", 5.57)):
        print(f"  {k:4s} {out[k]:.2f} grms (published {pub})")
        assert abs(out[k] - pub) < 0.05
    print(f"  MPE + 3 dB {out['mpe3']:.2f} grms (LSP-317 protoflight, 2 min/axis)")
    lo, hi = max(out["mpe3"], out["wm"]), math.hypot(out["mpe3"], out["wm"])
    print(f"  envelope {out['env']:.2f} grms, bounds [{lo:.2f}, {hi:.2f}]")
    f = np.geomspace(20, 2000, 20001)
    gov = asd_at(GEVS_WM, f) > 2 * asd_at(SPX_MPE, f)
    edges = f[np.flatnonzero(np.diff(gov.astype(int)))]
    print(f"  workmanship governs {edges[0]:.1f}-{edges[1]:.0f} Hz")
    # share of mean-square in the envelope contributed where workmanship governs
    fe = np.geomspace(20, 2000, 200001)
    e = envelope(fe); g2 = np.trapezoid(e, fe)
    msk = asd_at(GEVS_WM, fe) > 2 * asd_at(SPX_MPE, fe)
    g2w = np.trapezoid(np.where(msk, e, 0), fe)
    print(f"  mean-square share from workmanship band {g2w/g2*100:.0f} %")
    print(f"  D1 teaching level {out['d1']:.2f} grms; envelope/D1 = {out['env']/out['d1']:.3f}"
          f" ({20*math.log10(out['env']/out['d1']):.2f} dB in grms)")
    print(f"  3-sigma input {3*out['env']:.1f} g")
    print(f"  qual/acc ratio {out['q']/out['a']:.4f}; 10^(3/20) = {10**(3/20):.4f}; sqrt2 = {math.sqrt(2):.4f}")
    # hand calc of GEVS acceptance (Problem 3.1): segments
    segs = []
    for (f1, p1), (f2, p2) in zip(GEVS_A[:-1], GEVS_A[1:]):
        segs.append(grms([(f1, p1), (f2, p2)]) ** 2)
    print("  GEVS acceptance segment mean-squares", [round(s, 2) for s in segs], "sum", round(sum(segs), 2))
    # envelope break points (Table 3.4): parents' break points plus crossings
    fx = sorted(set([b[0] for b in SPX_MPE] + [b[0] for b in GEVS_WM] + [float(e) for e in edges]))
    bp = [(fq, float(envelope(np.array([fq]))[0])) for fq in fx]
    print("  envelope break points:", [(round(a, 1), round(b, 4)) for a, b in bp])
    print(f"  grms of break-point table {grms(bp):.3f} (numerical {out['env']:.3f})")
    # TriScape100 14.1 grms vs envelope
    print(f"  TriScape100 rating 14.1 grms / envelope = {14.1/out['env']:.2f}")
    # Problem 3.3: flat 7.0 grms MPE 20-2000 Hz
    p_flat = 7.0 ** 2 / 1980
    alt = lambda f: np.maximum(2 * p_flat * np.ones_like(f), asd_at(GEVS_WM, f))
    print(f"  P3.3 flat MPE 7.0 grms -> ASD {p_flat:.5f}; +3 dB {7*math.sqrt(2):.2f} grms;"
          f" envelope with workmanship {grms_fn(alt):.2f} grms")
    return out


# ---------------------------------------------------------------- B P95/50
def part_b():
    print("== B P95/50 ==")
    x = np.array([0.010, 0.014, 0.018])     # synthetic flight ASDs at one frequency, g^2/Hz
    y = np.log10(x); n = len(y); m = y.mean(); s = y.std(ddof=1)
    zp = stats.norm.ppf(0.95)
    k50 = stats.nct.ppf(0.50, df=n - 1, nc=zp * math.sqrt(n)) / math.sqrt(n)
    k90 = stats.nct.ppf(0.90, df=n - 1, nc=zp * math.sqrt(n)) / math.sqrt(n)
    p9550 = 10 ** (m + k50 * s); p95inf = 10 ** (m + zp * s)
    print(f"  n={n} mean(log)={m:.4f} s={s:.4f}; z95={zp:.3f}; k(95/50)={k50:.3f}; k(95/90)={k90:.3f}")
    print(f"  geometric mean {10**m:.4f}; P95 (k=z) {p95inf:.4f}; P95/50 {p9550:.4f}; P95/90 {10**(m+k90*s):.4f} g2/Hz")
    print(f"  P3.2 ratio P95/90 / P95/50 = {10**(m+k90*s)/p9550:.2f}")
    print(f"  P95/50 + 3 dB {2*p9550:.4f} g2/Hz; ratio to max observed {p9550/x.max():.2f}")
    # large-n check: k50 -> z95
    kbig = stats.nct.ppf(0.50, df=9999, nc=zp * 100) / 100
    print(f"  check n=10000: k50={kbig:.3f} -> z95")
    return dict(k50=k50, p9550=p9550)


# ---------------------------------------------------------------- C fatigue
def part_c(a):
    print("== C time-level equivalence (illustrative) ==")
    for b in (4, 6, 8):
        # damage ~ t * G^b ; compare LSP-317 (MPE+3dB, 2 min) with EOSAT-1 envelope 1 min
        r = (1 / 2) * (a["env"] / a["mpe3"]) ** b
        # time at MPE (SpaceX T6-2 PF, 1 min) equivalent to 1 min at MPE+3dB
        t_eq = 1 * (math.sqrt(2)) ** b
        spx = (a["mpe"] / a["env"]) ** b
        print(f"  b={b}: damage(env 1 min)/damage(LSP 2 min) = {r:.2f} (LSP/env {1/r:.2f}); SpaceX 1 min at MPE / env"
              f" = {spx:.3f}; 1 min at +3 dB = {t_eq:.0f} min at MPE")


# ---------------------------------------------------------------- D sine and QS
def part_d():
    print("== D sine and quasi-static ==")
    a_lat, a_ax = 1.5, 1.4              # RPUG v11 Table 4-2 MPE, g
    k = 1.25                            # GEVS Table 2.2-2 protoflight sine factor
    octs = math.log2(100 / 5)
    print(f"  sweep 5-100 Hz {octs:.3f} oct; at 4 oct/min {octs/4:.2f} min; at 2 oct/min {octs/2:.2f} min")
    for nm, a in (("lateral", a_lat), ("axial", a_ax)):
        apf = k * a; d5 = apf * G0 / (2 * math.pi * 5) ** 2
        fc = math.sqrt(apf * G0 / 12.7e-3) / (2 * math.pi)
        print(f"  {nm}: PF {apf:.3f} g; disp at 5 Hz {d5*1e3:.1f} mm 0-pk; crossover for 12.7 mm {fc:.2f} Hz")
    print(f"  sine needed if f1 < {1.5*100:.0f} Hz")
    m = 12.378  # wet mass, prop.yaml 12.0 + 0.378 kg iodine (iodine baseline 2026-12-04; was 12.40)
    for nm, n in (("axial", 10.0), ("lateral", 17.0)):
        F = m * n * G0; print(f"  QS {nm}: limit {n} g -> {F/1e3:.2f} kN; x1.25 {n*1.25:.2f} g -> {1.25*F/1e3:.2f} kN")


# ---------------------------------------------------------------- E TVAC
def part_e():
    print("== E TVAC ==")
    pred = {"battery": (5.0, 22.0), "obc": (-12.6, 33.0)}
    rating = {"battery": (0.0, 45.0), "obc": (-25.0, 65.0)}  # OBC: S2 X1 allowable range (review 2026-12-03; was +85 assumed)
    red = {"battery": (0.0, 45.0), "obc": (-20.0, 70.0)}
    res = {}
    for u, (lo, hi) in pred.items():
        g = (lo - 10, hi + 10)                       # GEVS protoflight
        acc = (lo - 5, hi + 5); q = (acc[0] - 5, acc[1] + 5)   # ECSS acceptance then qualification margin
        assert g == q
        res[u] = g
        print(f"  {u}: predicted {lo:+.1f}..{hi:+.1f}; acceptance {acc[0]:+.1f}..{acc[1]:+.1f}; PF/qual "
              f"{g[0]:+.1f}..{g[1]:+.1f}; vs rating cold {g[0]-rating[u][0]:+.1f} K hot {rating[u][1]-g[1]:+.1f} K;"
              f" vs MCS red cold {g[0]-red[u][0]:+.1f} K hot {red[u][1]-g[1]:+.1f} K")
    # calculated range before thermal balance (ECSS-E-ST-31: uncertainty >= 10 K before TB)
    print("  if the simulator ranges were 'calculated', predicted = calc +/- 10 K, PF = calc +/- 20 K:"
          f" battery {pred['battery'][0]-20:+.0f}..{pred['battery'][1]+20:+.0f}, OBC "
          f"{pred['obc'][0]-20:+.1f}..{pred['obc'][1]+20:+.1f}")
    span = res["obc"][1] - res["obc"][0]
    cyc = 2 * span / 1.0 / 60 + 2 * (2 + 3)
    camp = 4 * cyc + 24 + 8 + 24
    print(f"  span {span:.1f} K; cycle {cyc:.2f} h; 4-cycle campaign {camp:.1f} h = {camp/24:.1f} d")
    # GEVS 12-cycle workmanship goal: cycles left to unit/subsystem level
    print(f"  12-cycle goal: system 4 cycles leaves {12-4} cycles to unit level (GEVS Table 2.6-1 note)")


# ---------------------------------------------------------------- F trade
OPTIONS = ["PFM only", "EM (FlatSat) + PFM", "QM + FM"]
CRIT = [  # name, weight, scores per option (1-5, higher is better) [ASSUMPTION, stated in Ch. 3]
    ("Cost", 0.25, [5, 4, 2]),
    ("Schedule", 0.20, [4, 4, 2]),
    ("Risk retired before flight-unit integration", 0.25, [1, 4, 5]),
    ("Flight-unit life consumed by test", 0.10, [3, 3, 5]),
    ("Software and procedure validation", 0.20, [2, 5, 4]),
]


def score(weights):
    w = np.array(weights) / sum(weights)
    S = np.array([c[2] for c in CRIT], float)
    return w @ S


def part_f():
    print("== F model philosophy trade ==")
    w0 = [c[1] for c in CRIT]
    s0 = score(w0)
    for o, s in zip(OPTIONS, s0):
        print(f"  {o:20s} {s:.2f}")
    best = int(np.argmax(s0))
    flips = []
    for i, c in enumerate(CRIT):
        for f in (0.5, 1.5, 2.0):
            w = list(w0); w[i] *= f
            b = int(np.argmax(score(w)))
            if b != best:
                flips.append((c[0], f, OPTIONS[b]))
    print("  one-at-a-time weight changes x0.5/x1.5/x2 that change the winner:", flips)
    rng = np.random.default_rng(20261201)
    W = rng.dirichlet(np.ones(len(CRIT)), 10000)
    wins = np.bincount([int(np.argmax(score(w))) for w in W], minlength=3)
    print(f"  random weights (Dirichlet(1), n=10000, seed 20261201): wins {dict(zip(OPTIONS, wins.tolist()))}")
    # break-even: weight on cost needed for PFM-only to win
    for wc in np.arange(0.25, 5.0, 0.01):
        w = list(w0); w[0] = wc
        if int(np.argmax(score(w))) == 0:
            print(f"  PFM-only wins once cost carries {wc/sum(w)*100:.0f} % of the total weight"
                  f" (other weights unchanged relative to each other)")
            break
    return s0


def main():
    a = part_a(); part_b(); part_c(a); part_d(); part_e(); part_f()


if __name__ == "__main__":
    main()
