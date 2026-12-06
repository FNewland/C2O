#!/usr/bin/env python3
"""L1 review (2026-12-03): independent recomputation of key results.

Each check uses a route different from the chapter script that produced the number
(closed form against numerical, a different averaging variable, Monte Carlo against
product rule, ordinal-day arithmetic against calendar arithmetic) and compares the two.

Run:  python3 books/L1-space-law-licensing-export/analysis/review_independent_checks.py
Writes analysis/review_independent_checks.json.  Standard library + numpy + scipy + PyYAML.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


def js(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


orbit, ttc, payload, prop = load("orbit.yaml"), load("subsystems/ttc.yaml"), load("subsystems/payload.yaml"), load("subsystems/prop.yaml")
base, c03, c04, c05 = js("00_baseline_check.json"), js("ch03_registration.json"), js("ch04_radio.json"), js("ch05_filing.json")
c07, c08, c10, c12 = js("ch07_rsssa.json"), js("ch08_export.json"), js("ch10_insurance_mpl.json"), js("ch12_debris.json")

MU = 398600.4418e9          # m^3/s^2
RE = 6378.137e3             # m
YEAR = 365.25 * 86400.0
G0 = 9.80665
H = float(orbit["altitude_km"]) * 1e3
B = 77.9
CIRA = [(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473), (130, 8.484e-9, 12.636),
        (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105),
        (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
        (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835), (700, 3.614e-14, 88.667),
        (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05), (1000, 3.019e-15, 268.00)]
CH = np.array([c[0] for c in CIRA]) * 1e3
CR = np.array([c[1] for c in CIRA])
CS = np.array([c[2] for c in CIRA]) * 1e3


def rho(h, k=1.0):
    h = np.asarray(h, float)
    i = np.clip(np.searchsorted(CH, h, side="right") - 1, 0, len(CH) - 1)
    return k * CR[i] * np.exp(-(h - CH[i]) / CS[i])


R = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "checks": []}


def record(name, chapter_value, independent, route, tol):
    ok = abs(float(chapter_value) - float(independent)) <= tol
    R["checks"].append({"check": name, "chapter_value": chapter_value, "independent": independent,
                        "route": route, "tolerance": tol, "pass": ok})


# 1-2  Natural decay, circular: quadrature t = int B / (rho sqrt(mu a)) da (no time stepping)
def quad_life(h0, k):
    a = np.linspace(RE + 120e3, RE + h0, 400001)
    return np.trapezoid(B / (rho(a - RE, k) * np.sqrt(MU * a)), a) / YEAR


record("natural lifetime 513 km, mean (yr)", base["H4"]["natural_mean_yr"], round(quad_life(H, 1.0), 2),
       "trapezoid quadrature of the circular decay integral", 0.006)
record("natural lifetime 513 km, solar min (yr)", base["H4"]["natural_solmin_yr"], round(quad_life(H, 0.35), 2),
       "quadrature; also equals mean / 0.35 (time-rescaling limit)", 0.006)


# 3-4  Eccentric disposal orbit: average over MEAN anomaly (Kepler solve), LSODA integrator
M = np.linspace(0, 2 * math.pi, 1441)[:-1]


def ecc_life(ha, hp, k):
    def f(_t, y):
        a, e = y[0], max(y[1], 0.0)
        E = M.copy()
        for _ in range(30):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        r = a * (1 - e * np.cos(E))
        v = np.sqrt(MU * (2 / r - 1 / a))
        cosnu = (np.cos(E) - e) / (1 - e * np.cos(E))
        aD = 0.5 * rho(r - RE, k) * v * v / B
        dadt = np.mean(-2 * a * a * v / MU * aD)
        dedt = np.mean(-2 * (e + cosnu) / v * aD) if e > 1e-7 else 0.0
        return [dadt, dedt]

    def ev(_t, y):
        return y[0] * (1 - max(y[1], 0.0)) - RE - 120e3
    ev.terminal = True
    a0 = RE + (ha + hp) / 2
    e0 = (ha - hp) / (2 * a0)
    s = solve_ivp(f, (0, 100 * YEAR), [a0, e0], method="LSODA", events=ev, rtol=1e-9, atol=[1e-3, 1e-12],
                  max_step=5 * 86400)
    return s.t_events[0][0] / YEAR


record("residual lifetime 513 x 390 km, mean (yr)", base["H4"]["disposal_mean_yr"], round(ecc_life(H, 390e3, 1.0), 2),
       "mean-anomaly averaging with Kepler solve, LSODA", 0.011)
record("residual lifetime 513 x 390 km, solar min (yr)", base["H4"]["disposal_solmin_yr"], round(ecc_life(H, 390e3, 0.35), 2),
       "as above", 0.011)

# 5  Disposal dv by energy: v_c - v_apo with v_apo from the vis-viva energy of the transfer ellipse
r1, rp = RE + H, RE + 390e3
eps = -MU / (r1 + rp)
v_apo = math.sqrt(2 * (eps + MU / r1))
record("disposal dv (m/s)", base["H4"]["dv_disposal_mps"], round(math.sqrt(MU / r1) - v_apo, 2),
       "specific orbital energy of the 513 x 390 km ellipse", 0.006)

# 6  Period from mean motion and Kepler's third law
n_rev_day = float(orbit["tle_line2"].split()[7])
P_min = 1440.0 / n_rev_day
a_kep = (MU * (P_min * 60 / (2 * math.pi)) ** 2) ** (1 / 3)
record("period from mean motion (min)", 94.49, round(2 * math.pi * math.sqrt(a_kep ** 3 / MU) / 60, 2),
       "round trip through Kepler's third law", 0.006)

# 7-8  GSD and swath (IFOV route; spherical by central angle)
p = float(payload["pixel_pitch_um"]) * 1e-6
f = float(payload["focal_length_mm"]) * 1e-3
N = int(payload["pixels_across_track"])
ifov = p / f
gsd = H * ifov
half = math.atan(N * p / 2 / f)
sw_flat = 2 * H * math.tan(half) / 1e3
# spherical: nadir angle half -> central angle via law of sines
gamma = math.asin((RE + H) / RE * math.sin(half)) - half
sw_sph = 2 * RE * gamma / 1e3
record("GSD at nadir (m)", 33.39, round(gsd, 2), "h x IFOV, IFOV = pitch / focal length", 0.006)
record("swath, flat Earth (km)", 273.5, round(sw_flat, 1), "2 h tan(FOV/2)", 0.06)
record("swath, spherical Earth (km)", 274.3, round(sw_sph, 1), "central angle from the law of sines", 0.06)

# 9  Diffraction limit at 865 nm, 30 mm aperture (E-1)
record("diffraction-limited ground resolution 865 nm (m)", 18.0, round(1.22 * 865e-9 / 0.030 * H, 1),
       "Rayleigh 1.22 lambda / D x h", 0.06)

# 10-12  Article 21 excess at nadir, NOMINAL 2 W, sc gain 3 dBi, closed form
def rs(bps, mod, coding):
    r = bps * 255 / 223 * 1115 / 1107
    if coding == "CONV_RS":
        r *= 2
    return r / (2 if mod == "QPSK" else 1)


eirp = 10 * math.log10(2.0) + float(ttc["sc_gain_dbi"])
spread = 10 * math.log10(4 * math.pi * H ** 2)
for tier in ttc["tm_rate_tiers"]:
    Rs = rs(tier["bps"], tier["modulation"], tier["coding"])
    frac = min(1.0, 4000.0 / Rs)          # flat top of the root-raised-cosine PSD = 1/Rs
    pfd = eirp - spread + 10 * math.log10(frac)
    chapter = c04["worst_excess"][f"{tier['name']}_NOMINAL"]["worst_excess_dB"]
    record(f"Article 21 excess at nadir, {tier['name']} at 2 W (dB)", chapter, round(pfd + 144.0, 1),
           "EIRP - 10log(4 pi h^2) + 10log(4 kHz / Rs), limit -144 dB(W/m2)/4 kHz", 0.06)
    record(f"necessary bandwidth {tier['name']} (Hz)", [r for r in c04["rungs"] if r["name"] == tier["name"]][0]["occ_bw"],
           round(1.35 * Rs), "(1 + alpha) Rs from the coding chain", 2)

# 13  Slant range at 5 deg elevation (law of sines)
el = math.radians(5.0)
nadir = math.asin(RE / (RE + H) * math.cos(el))
central = math.pi / 2 - el - nadir
slant = (RE + H) * math.sin(central) / math.cos(el) / 1e3
record("slant range at 5 deg (km)", 2111.7, round(slant, 1), "law of sines in the Earth-centre triangle", 0.06)

# 14  Filing calendar by ordinal days
t0 = dt.date(2026, 8, 20)
record("days T-0 minus API preferred date", 730, t0.toordinal() - dt.date(2024, 8, 20).toordinal(), "ordinal days", 0)
lat = dt.date.fromordinal(t0.toordinal() - 60 - 126)
R["checks"].append({"check": "latest ISED application", "chapter_value": "2026-02-15", "independent": lat.isoformat(),
                    "route": "ordinal days: T-0 - 60 - 126", "tolerance": 0, "pass": lat.isoformat() == "2026-02-15"})

# 15  Casualty: Poisson P(N>=2) ~ lambda^2/2 and P(N>=1) = 1 - exp(-lambda)
lam = c12["D8"]["casualty_expectation"]
record("P(N>=2) Poisson (x1e-10)", 5.245, round((1 - math.exp(-lam) - lam * math.exp(-lam)) * 1e10, 3),
       "1 - e^-l (1 + l), exact Poisson tail", 0.002)

# 16  Disposal reliability by Monte Carlo (block states sampled), against the product rule 0.8552
random.seed(20261203)
blocks = c12["D7"]["blocks"]
n, okc = 400000, 0
for _ in range(n):
    up = True
    for b in blocks:
        units = [random.random() < b["unit_R"] for _ in range(b["n"])]
        up &= any(units) if b["kind"] == "parallel" else all(units)
        if not up:
            break
    okc += up
pmc = okc / n
record("probability of successful disposal (Monte Carlo, 4e5 trials)", c12["D7"]["P_disposal"], round(pmc, 4),
       "Monte Carlo over unit states; 1-sigma 0.0006", 0.002)

# 17  Thruster threshold and total impulse
record("150 lbf in N", 667.23, round(150 * 4.4482216152605, 2), "exact lbf definition", 0.006)
# iodine baseline (2026-12-04): total impulse of the 0.378 kg load at the design Isp (S5 Ch 12)
record("total impulse of the iodine load (N s)", 4319, round(float(prop["propellant_mass_kg"]) * float(prop["isp_s"]) * G0),
       "m Isp g0 at 1165 s", 1)
# former module (0.400 kg LMP-103S, mean Isp 208 s), kept for the former-baseline example
record("former total impulse capacity (N s)", 816, round(0.400 * 0.5 * (220 + 196) * G0), "m Isp g0 with mean Isp 208 s", 1)

# 18  Ground-track maximum latitude
record("maximum latitude of the ground track (deg)", c12["D9"]["max_latitude_ground_track_deg"],
       round(180 - float(orbit["inclination_deg"]), 2), "180 - i for a retrograde orbit", 0.006)

# 19  Ballistic coefficient behind B
record("B from m / (C_D A) (kg/m2)", 77.9, round(12.0 / (2.2 * 0.07), 1), "12.0 kg, C_D 2.2, A 0.07 m2", 0.06)

R["n_checks"] = len(R["checks"])
R["n_pass"] = sum(c["pass"] for c in R["checks"])
(HERE / "review_independent_checks.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
for c in R["checks"]:
    print(f"{'PASS' if c['pass'] else 'FAIL'}  {c['check']}: chapter {c['chapter_value']}  independent {c['independent']}  ({c['route']})")
print(f"{R['n_pass']} / {R['n_checks']} pass")
