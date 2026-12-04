"""Reviewer's independent recomputations for S3 (REVIEW.md section 2).

Each check takes a route different from the author's script: numerical
integration where the author used a closed form, first principles where the
author used a fitted constant, or a limiting case. Stdlib + numpy only.
Writes analysis/out/R_review_checks.json.
"""
import json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
MU, RE = 398600.4418, 6378.137
res = {}

def rec(key, mine, author, unit, route):
    res[key] = dict(reviewer=mine, author=author, unit=unit, route=route,
                    rel_diff_pct=None if author in (None, 0) else 100 * (mine - author) / author)
    print(f"{key:34s} reviewer {mine:12.5g}  author {author!s:>10}  {unit:6s} {route}")

# 1 period and semi-major axis from mean motion (Kepler, no J2)
T = 86400 / 15.24
a = (MU * (T / (2 * math.pi)) ** 2) ** (1 / 3)
rec("period_min", T / 60, 94.49, "min", "Kepler from n")
# 2 J2 nodal rate: secular formula evaluated directly in rad/s then deg/day
J2 = 1.08263e-3; n = 2 * math.pi / T; i = math.radians(97.39)
dO = -1.5 * n * J2 * (RE / a) ** 2 * math.cos(i)
rec("node_rate_deg_day", math.degrees(dO) * 86400, 0.9872, "deg/d", "J2 secular, SI")

# 3/4 eclipse fraction by sampling the orbit (cylindrical shadow), not the acos formula
def ecl_frac(beta_deg, N=200000):
    b = math.radians(beta_deg); u = np.linspace(0, 2 * np.pi, N, endpoint=False)
    sr = np.cos(b) * np.cos(u)                 # Sun component along the radius vector
    perp = a * np.sqrt(1 - sr ** 2)
    return np.mean((sr < 0) & (perp < RE))
for bd, auth in ((-30.66, 0.358), (-20.6, 0.370)):
    rec(f"eclipse_frac_beta{bd}", ecl_frac(bd), auth, "-", "sampled shadow test")

# 5/6 orbit-average generation: numerical face-by-face projection in the orbit frame
K_BOL = 1361 * 0.295 * 0.85 * (1 - 0.0020 * (65 - 28)) * 0.97 * 0.95
rec("K_BOL", K_BOL, 291.2, "W/m2", "product of config factors")
faces = {  # normal in (radial, along-track, orbit-normal) frame; area m2 (eps.yaml)
    "+X": ((0, 1, 0), 0.060), "-X": ((0, -1, 0), 0.060), "+Y": ((0, 0, 1), 0.030),
    "-Y": ((0, 0, -1), 0.030), "+Z": ((1, 0, 0), 0.018)}
def gen(beta_deg, K, N=200000):
    b = math.radians(beta_deg); u = np.linspace(0, 2 * np.pi, N, endpoint=False)
    s = np.stack([np.cos(b) * np.cos(u), -np.cos(b) * np.sin(u), np.full_like(u, math.sin(b))])
    lit = ~((s[0] < 0) & (a * np.sqrt(1 - s[0] ** 2) < RE))
    p = np.zeros_like(u)
    for nrm, A in faces.values():
        p += A * np.clip(np.dot(nrm, s), 0, None)
    p += 0.240 * math.cos(b)                   # single-axis tracked wings about the orbit normal
    return K * np.mean(p * lit)
rec("gen_BOL_worst_beta", gen(-30.66, K_BOL), 49.8, "W", "numerical projection")
rec("gen_EOL_worst_beta", gen(-30.66, K_BOL * 0.9175), 45.7, "W", "numerical projection")
rec("gen_BOL_longest_ecl", gen(-20.6, K_BOL), 52.0, "W", "numerical projection")

# 7 tumbling LEOP generation by Monte Carlo over random attitudes (vs Cauchy A/4)
rng = np.random.default_rng(7); v = rng.normal(size=(400000, 3)); v /= np.linalg.norm(v, axis=1)[:, None]
areas = np.array([0.060, 0.060, 0.030, 0.030, 0.018])
normals = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1]])
proj = np.clip(v @ normals.T, 0, None) @ areas
rec("tumble_gen_worst_beta", K_BOL * proj.mean() * (1 - 0.358), 9.26, "W", "Monte Carlo attitudes")

# 8 cell fill factor directly from datasheet points
rec("cell_FF", 2.411 * 16.71 / (2.700 * 17.2), 0.868, "-", "Vmp Jmp/(Voc Jsc)")
# 9 eclipse energy and DoD
E = 22.9 * 34.9 / 60
rec("eclipse_energy_Wh", E, 13.3, "Wh", "P t")
# 10 cycle life: integrate a Wohler-type law the other way (DoD that gives 16 700 cycles)
dod_req = (16700 / 618) ** (-1 / 1.88)
rec("NMC_DoD_for_16700_cycles_pct", 100 * dod_req, None, "%", "inverse of N=618 DoD^-1.88")
rec("NMC_cycles_at_13.34pct", 618 * 0.1334 ** -1.88, 27300, "cyc", "forward law")
rec("cycles_per_year", 86400 * 365.25 / T, 5566, "1/yr", "year / period")
# 11 shorted cell, UV-flag SoC
rec("V_7cells_full", 7 * 4.2, 29.4, "V", "7 x 4.2")
rec("SoC_at_UV_flag_pct", 100 * (28.4 - 24.0) / (33.6 - 24.0), 45.8, "%", "linear OCV")
# 12 hard short: Thevenin with harness
I = 33.6 / (0.32 + 0.03)
rec("hard_short_A", I, 96.0, "A", "Thevenin, Rh 0.03 ohm")
rec("hard_short_W_in_battery", I ** 2 * 0.32, 2949, "W", "I^2 R0")
# 13 LC resonance and buck fundamental
rec("LC_resonance_kHz", 1 / (2 * math.pi * math.sqrt(4.7e-6 * 10e-6)) / 1e3, 23.2, "kHz", "1/(2 pi sqrt LC)")
Iout = 15 * 0.88 / 5
# fundamental of a rectangular pulse of height Iout and duty D, by FFT
D = 0.183; N = 1 << 14; tt = np.arange(N) / N; w = np.where(tt < D, Iout, 0.0)
c1 = 2 * abs(np.fft.rfft(w)[1]) / N
rec("buck_switch_fundamental_A", c1, 0.913, "A", "FFT of pulse train")
# 14 AWG 26 resistance from wire diameter
d = 0.127e-3 * 92 ** ((36 - 26) / 39)
rec("AWG26_ohm_per_m", 1.7241e-8 / (math.pi * d ** 2 / 4), 0.1339, "ohm/m", "AWG geometric series")
# 15 ageing laws, limiting case of compounding
rec("age_compound_3yr", (1 - 0.0275) ** 3, 0.9197, "-", "compounded")
# 16 one wing string lost (EOL, worst beta)
rec("one_string_loss_W", 267.2 * 0.0543 * math.cos(math.radians(30.66)) * (1 - 0.3576), 8.0, "W", "tracked wing term")

(OUT / "R_review_checks.json").write_text(json.dumps(res, indent=1))
