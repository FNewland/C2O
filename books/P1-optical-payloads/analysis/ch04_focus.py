#!/usr/bin/env python3
"""P1 Chapter 4 -- focus, thermal defocus, colour and MTF across the field.

WE 4.3  Depth of focus per band: the quarter-wave criterion +/-2 lambda N^2
        and the defocus at which the diffraction MTF at Nyquist falls by 10 %,
        computed from the exact defocused OTF of a circular pupil
        (|OTF| = |int cos(4 pi W020 s (x - s/2)) h(x) dx| / pi, W020 in waves,
        s the pupil shift, h the chord of the overlap lens).
WE 4.4  Thermal defocus of a lens in an aluminium or titanium barrel; thermal
        glass constant from assumed glass data (flagged), allowable bulk
        temperature change for half the 443 nm depth of focus.
4.2.2   Longitudinal colour of a singlet and of a thin achromatic doublet
        corrected at 443 and 865 nm (residual secondary spectrum), from
        Sellmeier dispersion of a crown and a flint [ASSUMPTION: coefficients
        of the N-BK7 / F2 type as commonly tabulated; not verified this pass].
4.2.3   Distortion and lateral colour limits (Problems 3 and 6).
4.6     Polychromatic MTF at Nyquist versus field for the wavefront-error
        allocation of WE 4.1, with the design residual rising with field
        (Figure 4.4); detector aperture included.
Run: python3 books/P1-optical-payloads/analysis/ch04_focus.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P = 5.5e-6
N = 2.8
F_MM = 84.5
NYQ = 1 / (2 * P)
BANDS = [443, 560, 665, 865]
WIDTH = {443: 20, 560: 35, 665: 30, 865: 40}
NPX = 8192
rows, R = [], {}


def row(name, value, unit, inputs="", check=""):
    rows.append((name, value, unit, inputs, check))


def otf_defocus(xn, w020, n=4000):
    """|OTF| of a circular pupil (radius 1) with defocus W020 (waves, PV at edge) at x = nu/nu_c."""
    s = 2 * xn
    if s >= 2:
        return 0.0
    xs = np.linspace(s - 1, 1, n)               # overlap region in x (centre 0 and s)
    h = 2 * np.sqrt(np.clip(np.minimum(1 - xs ** 2, 1 - (xs - s) ** 2), 0, None))
    dx = xs[1] - xs[0]
    val = np.sum(np.cos(4 * math.pi * w020 * s * (xs - s / 2)) * h) * dx / math.pi
    return abs(val)


# ---------------------------------------------------------------- WE 4.3 depth of focus
dof = {}
for b in BANDS:
    lam = b * 1e-9
    xn = NYQ * lam * N
    m0 = otf_defocus(xn, 0.0)
    dz_q = 2 * lam * N * N                      # quarter-wave: W020 = lambda/4 -> dz = 8 N^2 lambda/4
    w_q = dz_q / (8 * N * N * lam)
    m_q = otf_defocus(xn, w_q)
    lo, hi = 0.0, 200e-6
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if otf_defocus(xn, mid / (8 * N * N * lam)) / m0 > 0.9:
            lo = mid
        else:
            hi = mid
    dz90 = 0.5 * (lo + hi)
    curve = [(dz * 1e6, otf_defocus(xn, dz / (8 * N * N * lam)) / m0) for dz in np.linspace(0, 60e-6, 121)]
    dof[b] = dict(m0=m0, dz_quarter_um=dz_q * 1e6, ratio_at_quarter=m_q / m0, strehl_quarter=math.exp(-(2 * math.pi * w_q / math.sqrt(12)) ** 2),
                  dz_mtf90_um=dz90 * 1e6, curve=curve)
    row(f"{b} nm: quarter-wave depth of focus +/-2 lambda N^2", f"{dz_q*1e6:.1f}", "um", "", f"MTF ratio there {m_q/m0:.3f}")
    row(f"{b} nm: defocus for 10 % MTF loss at Nyquist", f"{dz90*1e6:.1f}", "um", "exact defocused OTF", f"{dz90/dz_q:.2f} x quarter-wave")
row("Check: OTF routine at W020 = 0 vs closed form, 443 nm", f"{dof[443]['m0']:.4f}", "", "", "0.8567 closed form")
R["dof"] = dof
# Problem 5: 8 um shift at 443 nm
xn443 = NYQ * 443e-9 * N
r8 = otf_defocus(xn443, 8e-6 / (8 * N * N * 443e-9)) / dof[443]["m0"]
R["P5_8um_ratio_443"] = r8
row("P5: MTF ratio at Nyquist for 8 um defocus, 443 nm", f"{r8:.3f}", "", "", "8 um > 6.9 um quarter-wave limit")

# ---------------------------------------------------------------- WE 4.4 thermal defocus
ALPHA = {"aluminium 6061": 23.6e-6, "titanium Ti-6Al-4V": 8.6e-6}   # [ASSUMPTION] handbook-class CTEs
ALPHA_G = 7.1e-6        # [ASSUMPTION] crown glass CTE
DNDT = 1.7e-6           # [ASSUMPTION] crown glass dn/dT (relative to air), /K
N_G = 1.517             # [ASSUMPTION] crown glass index
gamma = DNDT / (N_G - 1) - ALPHA_G             # thermal glass constant (focal power change)
df_dT = -F_MM * 1e3 * gamma                    # um/K: focal length change of the lens
th = {}
for mat, a in ALPHA.items():
    mount = F_MM * 1e3 * a                     # um/K: image-plane motion of a barrel of length ~f
    net = mount - df_dT
    allow = 0.5 * dof[443]["dz_quarter_um"] / abs(net)
    th[mat] = dict(mount_um_K=mount, net_um_K=net, allowable_K_half_dof443=allow)
    row(f"{mat}: barrel image-plane motion", f"{mount:.2f}", "um/K", "f x alpha", "")
    row(f"{mat}: net defocus rate", f"{net:.2f}", "um/K", "barrel - lens focal shift", "")
    row(f"{mat}: allowed bulk change for half the 443 nm DOF", f"+/-{allow:.1f}", "K", "", "")
R["thermal"] = dict(gamma=gamma, df_dT_um_K=df_dT, mounts=th)
row("Thermal glass constant gamma = (dn/dT)/(n-1) - alpha_g", f"{gamma*1e6:.2f}", "1e-6/K", "assumed crown data", "")
row("Lens focal-length change df/dT = -f gamma", f"{df_dT:.2f}", "um/K", "", "")
# athermal condition: alpha_barrel = -gamma
row("Barrel CTE for a passively athermal singlet (alpha = -gamma)", f"{-gamma*1e6:.2f}", "1e-6/K", "", "below titanium (8.6)")

# ---------------------------------------------------------------- longitudinal colour (assumed Sellmeier)
CROWN = (1.03961212, 0.231792344, 1.01046945, 0.00600069867, 0.0200179144, 103.560653)   # [ASSUMPTION]
FLINT = (1.34533359, 0.209073176, 0.937357162, 0.00997743871, 0.0470450767, 111.886764)   # [ASSUMPTION]


def sell(lam_um, c):
    l2 = lam_um ** 2
    return math.sqrt(1 + c[0] * l2 / (l2 - c[3]) + c[1] * l2 / (l2 - c[4]) + c[2] * l2 / (l2 - c[5]))


lam_ref = 0.665
nref = sell(lam_ref, CROWN)
singlet = {b: F_MM * (nref - 1) / (sell(b / 1000, CROWN) - 1) for b in BANDS}
# thin achromat: powers phi1, phi2 with phi1 + phi2 = 1/f at 665, equal power at 443 and 865
na1, nb1 = sell(0.443, CROWN), sell(0.865, CROWN)
na2, nb2 = sell(0.443, FLINT), sell(0.865, FLINT)
nr1, nr2 = sell(lam_ref, CROWN), sell(lam_ref, FLINT)
# phi_i = k_i (n_i - 1); require k1 (na1 - nb1) + k2 (na2 - nb2) = 0 and k1 (nr1-1) + k2 (nr2-1) = 1/f
A = np.array([[na1 - nb1, na2 - nb2], [nr1 - 1, nr2 - 1]])
k1, k2 = np.linalg.solve(A, np.array([0.0, 1 / F_MM]))
ach = {b: 1 / (k1 * (sell(b / 1000, CROWN) - 1) + k2 * (sell(b / 1000, FLINT) - 1)) for b in BANDS}
R["colour"] = dict(singlet_f=singlet, achromat_f=ach, k=[k1, k2])
row("Crown singlet: focal length 443 / 865 nm (f = 84.5 at 665)", f"{singlet[443]:.3f} / {singlet[865]:.3f}", "mm", "assumed Sellmeier", f"spread {(singlet[865]-singlet[443])*1e3:.0f} um")
spread_ach = max(ach.values()) - min(ach.values())
row("Thin achromat (443 & 865 equalised): focal lengths 443/560/665/865", " / ".join(f"{ach[b]:.4f}" for b in BANDS), "mm", "", f"secondary spectrum {spread_ach*1e3:.0f} um")
R["secondary_spectrum_um"] = spread_ach * 1e3
row("Secondary spectrum vs 443 nm quarter-wave DOF", f"{spread_ach*1e3/dof[443]['dz_quarter_um']:.1f}", "x", "", "needs apochromatic correction")

row("Strehl at quarter-wave defocus (Marechal, rms = W020/sqrt 12)", f"{dof[443]['strehl_quarter']:.3f}", "", "", "")
row("P7: Al barrel allowance if the full 443 nm quarter-wave DOF is thermal", f"+/-{dof[443]['dz_quarter_um']/th['aluminium 6061']['net_um_K']:.1f}", "K", "", "")
for b in (560, 665):
    row(f"Achromat: {b} nm focus short of the 443/865 nm focus", f"{(ach[443]-ach[b])*1e3:.0f}", "um", "", "")

# ---------------------------------------------------------------- distortion and lateral colour
y_edge = NPX * P / 2 * 1e3                   # mm
dist_1px = P * 1e3 / y_edge * 100            # % distortion giving 1 px at the edge
R["distortion_1gsd_pct"] = dist_1px
row("P6: distortion giving 1 GSD (1 px) at the swath edge", f"{dist_1px:.4f}", "%", "1 px / 22.528 mm", "")
latc = 0.2 * P * 1e3 / y_edge
R["lateral_colour_0p2px_frac"] = latc
row("P3: lateral colour (443 vs 865) for 0.2 px at the edge", f"{0.2*P*1e6:.2f} um = {latc*1e6:.0f} ppm", "", "", "fraction of image height")

# ---------------------------------------------------------------- MTF across the field (allocation model)
# Lookup of mean aberrated/diffraction MTF ratio vs rms WFE, from random Zernike mixes (as ch04_wfe_budget)
rng = np.random.default_rng(4)
NG = 220
g = np.linspace(-1, 1, NG)
X, Y = np.meshgrid(g, g)
IN = X * X + Y * Y <= 1


def zern(j, x, y):
    r = np.sqrt(x * x + y * y)
    t = np.arctan2(y, x)
    return {4: math.sqrt(3) * (2 * r ** 2 - 1), 5: math.sqrt(6) * r ** 2 * np.sin(2 * t),
            6: math.sqrt(6) * r ** 2 * np.cos(2 * t), 7: math.sqrt(8) * (3 * r ** 3 - 2 * r) * np.sin(t),
            8: math.sqrt(8) * (3 * r ** 3 - 2 * r) * np.cos(t), 9: math.sqrt(8) * r ** 3 * np.sin(3 * t),
            10: math.sqrt(8) * r ** 3 * np.cos(3 * t), 11: math.sqrt(5) * (6 * r ** 4 - 6 * r ** 2 + 1)}[j]


CM = rng.normal(size=(60, 8))
CM /= np.sqrt((CM ** 2).sum(axis=1, keepdims=True))


def otf_ab(xn, sigma):
    """mean |OTF| (aberrated, absolute) at normalised frequency xn, x-direction."""
    s = 2 * xn
    if s >= 2:
        return 0.0
    xs = X - s
    inside = IN & (xs * xs + Y * Y <= 1)
    dZ = np.array([zern(j, X[inside], Y[inside]) - zern(j, xs[inside], Y[inside]) for j in range(4, 12)])
    ph = np.exp(1j * 2 * math.pi * sigma * (CM @ dZ))
    return float(np.mean(np.abs(ph.sum(axis=1)) / IN.sum()))


ALLOC_OTHER = math.sqrt(35.0 ** 2 + 30.0 ** 2 + 25.0 ** 2)      # fabrication, alignment, environment (WE 4.1)
fields = np.linspace(0, 1, 6)
mtf_det = 2 / math.pi
field_tab = {}
for b in BANDS:
    lams = np.linspace(b - WIDTH[b] / 2, b + WIDTH[b] / 2, 3)
    vals = []
    for h in fields:
        design = 20.0 + 30.0 * h * h                             # nm rms, axis 20, edge 50, field mean 30
        sig_nm = math.sqrt(design ** 2 + ALLOC_OTHER ** 2)
        otf = np.mean([otf_ab(NYQ * l * 1e-9 * N, sig_nm / l) for l in lams])
        vals.append(otf * mtf_det)
    field_tab[b] = dict(field=fields.tolist(), mtf_optics_det=vals)
    row(f"{b} nm: polychromatic optics x detector MTF at Nyquist, axis / edge", f"{vals[0]:.3f} / {vals[-1]:.3f}", "",
        "allocation model", f"diffraction x detector {2/math.pi*2/math.pi*(math.acos(NYQ*b*1e-9*N)-NYQ*b*1e-9*N*math.sqrt(1-(NYQ*b*1e-9*N)**2)):.3f}")
for b in BANDS:
    xd = NYQ * b * 1e-9 * N
    dl = 2 / math.pi * (math.acos(xd) - xd * math.sqrt(1 - xd * xd)) * mtf_det
    v = field_tab[b]["mtf_optics_det"]
    field_tab[b]["ratio_axis"] = v[0] / dl
    field_tab[b]["ratio_edge"] = v[-1] / dl
    row(f"{b} nm: aberration factor (allocation model / diffraction), axis / edge", f"{v[0]/dl:.3f} / {v[-1]/dl:.3f}", "", "", "A-01 = 0.75")
# Per-band focus compensation by strip-filter thickness: a plate of index n shifts focus by t (1 - 1/n)
N_SUB = 1.46            # [ASSUMPTION] fused-silica-class filter substrate
t_comp = spread_ach * 1e3 / (1 - 1 / N_SUB)
R["filter_thickness_for_secondary_um"] = t_comp
row("Filter-substrate thickness difference to cancel the secondary spectrum", f"{t_comp:.0f}", "um", "n = 1.46 assumed", "t = dz / (1 - 1/n)")

R["field_mtf"] = field_tab
R["design_profile"] = "20 + 30 h^2 nm rms (field mean 30 nm)"

with open(HERE / "ch04_focus.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)
print("| Quantity | Value | Unit | Inputs | Check |")
print("|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(str(x) for x in r_) + " |")
