#!/usr/bin/env python3
"""P1 Chapter 3 -- first-order optical design of the EOSAT-1 imager.

Computes
  WE 3.1  first-order parameters: f, D, FOV, image size, marginal-ray angle,
          image-space cone factor, Airy diameter.
  WE 3.2  relative illumination at the swath edge: the cos^4 law and an exact
          numerical projected-solid-angle integration over the exit pupil of a
          thin lens with the stop at the lens (two methods).
  3.2     ray-transfer-matrix model of a two-group image-space telecentric
          layout with EFL 84.5 mm and an F/2.8 entrance pupil (Figure 3.1),
          element clear apertures from marginal and chief rays at full field.
  3.2.3   interference-filter centre shift versus chief-ray angle, including
          the F/2.8 cone; last-element diameter versus chief-ray angle.
  3.3.2   central obscuration of an on-axis Cassegrain of the same f and D
          versus field angle.
  Problems 1, 3, 5, 7.
Assumptions are flagged [ASSUMPTION] and repeated in NUMBERS_ch03.md.
Run: python3 books/P1-optical-payloads/analysis/ch03_first_order.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
payload = yaml.safe_load(open(CFG / "subsystems" / "payload.yaml", encoding="utf-8"))
geometry = yaml.safe_load(open(CFG / "geometry.yaml", encoding="utf-8"))
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))

NPX = int(payload["pixels_across_track"])
P_MM = float(payload["pixel_pitch_um"]) * 1e-3
F_MM = float(payload["focal_length_mm"])
H_KM = float(orbit["altitude_km"])
N = 2.8                                     # X-02
BANDS = [443, 560, 665, 865]
N_EFF = 2.0                                 # [ASSUMPTION] effective index of the bandpass filter stack
B_LAST = 20.0                               # [ASSUMPTION] last element to image distance, mm
rows, R = [], {}


def row(name, value, unit, inputs="", check=""):
    rows.append((name, value, unit, inputs, check))


# ---------------------------------------------------------------- WE 3.1
L_img = NPX * P_MM
y_max = L_img / 2
half = math.atan(y_max / F_MM)
D = F_MM / N
U = math.atan(1 / (2 * N))                  # marginal-ray half-angle in image space (paraxial: 1/(2N))
cone = 1 / (1 + 4 * N * N)                  # sin^2 U for the exact cone
R["WE3_1"] = dict(image_line_mm=L_img, half_field_deg=math.degrees(half), fov_deg=2 * math.degrees(half),
                  D_mm=D, U_deg=math.degrees(U), sin2U=cone, paraxial_cone=1 / (4 * N * N),
                  cone_ratio=cone / (1 / (4 * N * N)),
                  airy_um={b: 2.44 * b * 1e-6 * N for b in BANDS})
row("Image line length 8192 x 5.5 um", f"{L_img:.3f}", "mm", "payload.yaml", "")
row("Full field of view", f"{2*math.degrees(half):.3f}", "deg", "", f"geometry.yaml fov_deg {geometry['payload']['fov_deg']}")
row("Entrance-pupil diameter f/N", f"{D:.1f}", "mm", "N = 2.8 [X-02]", "")
row("Image-space marginal half-angle atan(1/2N)", f"{math.degrees(U):.2f}", "deg", "", "")
row("Exact cone factor sin^2 U = 1/(1+4N^2)", f"{cone:.5f}", "", "", f"paraxial 1/4N^2 = {1/(4*N*N):.5f}, ratio {cone*4*N*N:.4f}")
for b in BANDS:
    row(f"Airy diameter 2.44 lambda N at {b} nm", f"{2.44*b*1e-3*N:.2f}", "um", "", "vs 5.5 um pixel")

# ---------------------------------------------------------------- WE 3.2 relative illumination
cos4 = math.cos(half) ** 4


def proj_solid_angle(y, a, z, n=1200):
    """Projected solid angle of a disc of radius a at axial distance z, seen from an
    image-plane point at height y (both normals along the axis): int z^2/d^4 dA."""
    rr = (np.arange(n) + 0.5) / n * a
    th = (np.arange(n) + 0.5) / n * 2 * math.pi
    Rr, Th = np.meshgrid(rr, th, indexing="ij")
    x = Rr * np.cos(Th) - y
    yy = Rr * np.sin(Th)
    d2 = x * x + yy * yy + z * z
    dA = Rr * (a / n) * (2 * math.pi / n)
    return float(np.sum(z * z / d2 ** 2 * dA))


a = D / 2
om0 = proj_solid_angle(0.0, a, F_MM)
om_edge = proj_solid_angle(y_max, a, F_MM)
om0_exact = math.pi * a * a / (a * a + F_MM * F_MM)
R["WE3_2"] = dict(cos4=cos4, ri_exact_stop_at_lens=om_edge / om0, om0_numeric=om0, om0_closed=om0_exact)
row("cos^4 at 14.928 deg", f"{cos4:.4f}", "", "", "")
row("Relative illumination, exact disc integral (stop at lens)", f"{om_edge/om0:.4f}", "", "F/2.8 pupil", f"differs from cos^4 by {(om_edge/om0/cos4-1)*100:+.2f} %")
row("On-axis projected solid angle, numeric / closed form", f"{om0:.6f} / {om0_exact:.6f}", "sr", "pi sin^2 U", "")
# distortion-free mapping with constant entrance pupil -> cos^4 independent of telecentricity
# (flux = L A cos(theta) dOmega, dOmega = p^2 cos^3(theta)/f^2)
row("Edge irradiance loss, any distortion-free lens with fixed pupil", f"{(1-cos4)*100:.1f}", "%", "cos(theta) x cos^3(theta)", "telecentricity does not remove it")
# signal consequence at the edge for SNR (shot-limited scaling sqrt)
R["edge_snr_factor_shot"] = math.sqrt(cos4)
row("Shot-limited SNR factor at swath edge sqrt(cos^4)", f"{math.sqrt(cos4):.3f}", "", "", "")

# ---------------------------------------------------------------- ray-transfer matrices: two-group telecentric layout
def T(d):
    return np.array([[1.0, d], [0.0, 1.0]])


def Lm(f):
    return np.array([[1.0, 0.0], [-1.0 / f, 1.0]])


f1, f2 = 120.0, 60.0                         # design choice for the paraxial model
d = f1 + f2 - f1 * f2 / F_MM                 # EFL = f1 f2 / (f1 + f2 - d)
s = d - f2                                   # stop at the front focal plane of group 2 -> telecentric
M = Lm(f2) @ T(d) @ Lm(f1)
efl = -1 / M[1, 0]
bfd = -M[0, 0] / M[1, 0]
# entrance pupil: image of the stop through group 1 (looking from object space)
# stop at distance s behind L1; image through L1 from the right: 1/so + 1/si = 1/f1 with so = s
si = 1 / (1 / f1 - 1 / s)                    # negative -> virtual, on the stop side
mag = -si / s
ep_pos = -si                                 # entrance pupil distance behind L1 (positive = to the right)
stop_d = D / abs(mag)                        # stop diameter giving a 30.2 mm entrance pupil
# trace marginal (on-axis) and chief (full field) rays from object space
yi = np.array([D / 2, 0.0])                  # marginal at L1: height = EP radius scaled from EP plane
# marginal ray: parallel to axis, height h_ep at the EP plane; at L1 same height (collimated)
m_at_L1 = np.array([D / 2, 0.0])
# chief ray: passes through EP centre at angle half; height at L1 = -half*ep_pos ... (EP is ep_pos to the right of L1)
c_at_L1 = np.array([-math.tan(half) * ep_pos, math.tan(half)])
def prop(ray):
    pts = [(0.0, ray[0])]
    r1 = Lm(f1) @ ray
    r_stop = T(s) @ r1
    pts.append((s, r_stop[0]))
    r_l2 = T(f2) @ r_stop
    pts.append((d, r_l2[0]))
    r_out = Lm(f2) @ r_l2
    r_img = T(bfd) @ r_out
    pts.append((d + bfd, r_img[0]))
    return pts, r_out, r_stop
mp, m_out, m_stop = prop(m_at_L1)
cp, c_out, c_stop = prop(c_at_L1)
ca_L1 = 2 * (abs(c_at_L1[0]) + D / 2)
ca_L2 = 2 * (abs(cp[2][1]) + abs(mp[2][1]))
R["layout"] = dict(f1=f1, f2=f2, d=d, stop_from_L1=s, efl=efl, bfd=bfd, track=d + bfd,
                   ep_from_L1=ep_pos, ep_mag=mag, stop_diam=stop_d, chief_at_stop=c_stop[0],
                   image_height=cp[3][1], cra_deg=math.degrees(math.atan(c_out[1])),
                   ca_L1=ca_L1, ca_L2=ca_L2, marginal_pts=mp, chief_pts=cp,
                   marginal_out_angle_deg=math.degrees(math.atan(-m_out[1])))
row("Paraxial model: group focal lengths f1 / f2", f"{f1:.0f} / {f2:.0f}", "mm", "design choice", "")
row("Paraxial model: separation d for EFL 84.5 mm", f"{d:.2f}", "mm", "d = f1+f2-f1 f2/f", f"matrix EFL {efl:.2f}")
row("Paraxial model: stop behind group 1", f"{s:.2f}", "mm", "front focal plane of group 2", "")
row("Paraxial model: back focal distance", f"{bfd:.2f}", "mm", "-A/C", f"closed form f2(f1-d)/(f1+f2-d) = {f2*(f1-d)/(f1+f2-d):.2f}")
row("Paraxial model: total track L1 to image", f"{d+bfd:.1f}", "mm", "", "")
row("Paraxial model: entrance pupil behind L1 / magnification", f"{ep_pos:.1f} / {mag:.3f}", "mm / -", "stop imaged by group 1", "")
row("Paraxial model: stop diameter for 30.2 mm entrance pupil", f"{stop_d:.1f}", "mm", "", "")
row("Paraxial model: chief-ray height at stop", f"{c_stop[0]:.2e}", "mm", "", "zero: stop is the aperture stop")
row("Paraxial model: image height at full field", f"{cp[3][1]:.3f}", "mm", "", f"target {y_max:.3f}")
row("Paraxial model: chief-ray angle in image space", f"{math.degrees(math.atan(c_out[1])):.2e}", "deg", "", "telecentric")
row("Paraxial model: clear aperture group 1 / group 2", f"{ca_L1:.1f} / {ca_L2:.1f}", "mm", "|chief| + |marginal|", "envelope 98.3 mm")

# ---------------------------------------------------------------- filter shift and last element diameter vs CRA
def shift_nm(lam, theta_deg, n_eff=N_EFF):
    t = math.radians(theta_deg)
    return lam * (1 - math.sqrt(1 - (math.sin(t) / n_eff) ** 2))


def shift_cone_nm(lam, cra_deg, n_eff=N_EFF, nring=400):
    """Mean centre shift over a uniformly filled F/N cone around the chief ray."""
    c = math.radians(cra_deg)
    uu = (np.arange(nring) + 0.5) / nring * U
    ph = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    UU, PH = np.meshgrid(uu, ph, indexing="ij")
    # incidence angle of a ray at angle uu from the chief ray, azimuth ph
    cosi = np.cos(c) * np.cos(UU) - np.sin(c) * np.sin(UU) * np.cos(PH)
    inc = np.arccos(np.clip(cosi, -1, 1))
    w = np.sin(UU) * np.cos(UU)              # projected solid-angle weight
    sh = lam * (1 - np.sqrt(1 - (np.sin(inc) / n_eff) ** 2))
    return float((sh * w).sum() / w.sum())


fs = {}
for cra in (0.0, 5.0, 10.0, half * 180 / math.pi):
    fs[f"{cra:.2f}"] = {b: dict(chief=shift_nm(b, cra), cone=shift_cone_nm(b, cra)) for b in BANDS}
    dl = 2 * (y_max - B_LAST * math.tan(math.radians(cra))) + B_LAST / N
    fs[f"{cra:.2f}"]["last_element_mm"] = dl
    row(f"CRA {cra:.2f} deg: 665 nm shift chief / with F/2.8 cone", f"{shift_nm(665, cra):.2f} / {shift_cone_nm(665, cra):.2f}", "nm", "n_eff = 2.0 [ASSUMPTION]", "")
    row(f"CRA {cra:.2f} deg: last-element diameter (b = 20 mm)", f"{dl:.1f}", "mm", "2(y - b tan c) + b/N", "")
R["filter_shift"] = fs
# small-angle check: shift ~ lam theta^2 / (2 n^2)
t = math.radians(half * 180 / math.pi)
R["filter_shift_small_angle_665_edge"] = 665 * t * t / (2 * N_EFF ** 2)
row("Check: small-angle shift lam theta^2/(2 n^2) at 14.93 deg, 665 nm", f"{665*t*t/(2*N_EFF**2):.2f}", "nm", "", f"exact {shift_nm(665, half*180/math.pi):.2f}")
# Problem 3
R["P3_10deg_665"] = shift_nm(665, 10.0)
row("P3: 665 nm filter at 10 deg chief ray", f"{shift_nm(665, 10.0):.2f}", "nm", "n_eff 2.0", f"n_eff 1.8: {shift_nm(665,10.0,1.8):.2f}")
# Band-width fraction
for b, w in zip(BANDS, (20, 35, 30, 40)):
    R[f"edge_shift_frac_{b}"] = shift_cone_nm(b, half * 180 / math.pi) / w
row("Edge (non-telecentric) cone shift as fraction of 30 nm 665 band", f"{shift_cone_nm(665, half*180/math.pi)/30*100:.0f}", "%", "", "")

# ---------------------------------------------------------------- Cassegrain obscuration vs field
f_p = D * 1.0                                 # [ASSUMPTION] F/1.0 primary
m_s = F_MM / f_p
b_back = 15.0                                 # [ASSUMPTION] image 15 mm behind primary vertex
d_s = (m_s * f_p - b_back) / (m_s + 1)
cas = []
for fov in np.linspace(0, 30, 31):
    th = math.radians(fov / 2)
    Ds = D * (f_p - d_s) / f_p + 2 * d_s * math.tan(th)
    cas.append((float(fov), Ds / D))
eps_eosat = D * (f_p - d_s) / f_p + 2 * d_s * math.tan(half)
R["cassegrain"] = dict(f_primary=f_p, m=m_s, sep=d_s, back=b_back, curve=cas,
                       eps_on_axis=(f_p - d_s) / f_p, eps_eosat=eps_eosat / D,
                       image_over_aperture=L_img / D)
row("Cassegrain (F/1 primary): secondary magnification", f"{m_s:.2f}", "", "f / f_primary", "")
row("Cassegrain: mirror separation", f"{d_s:.2f}", "mm", "d = (m f1 - b)/(m+1)", "")
row("Cassegrain: obscuration ratio on axis", f"{(f_p-d_s)/f_p:.3f}", "", "", "")
row("Cassegrain: obscuration ratio for 29.856 deg field", f"{eps_eosat/D:.3f}", "", "", "secondary larger than primary if > 1")
row("Image line / aperture diameter", f"{L_img/D:.2f}", "", "45.056 / 30.2", "focal plane larger than the beam")

# ---------------------------------------------------------------- problems
# P1: 10 m GSD imager
f10 = P_MM * 1e-3 * H_KM * 1e3 / 10.0 * 1e3
N_q1 = 5.5e-6 / 665e-9
R["P1"] = dict(f_mm=f10, N_Q1=N_q1, D_Q1=f10 / N_q1, image_mm=NPX * 0 + 273.535e3 / 10 * P_MM)
row("P1: focal length for 10 m GSD", f"{f10:.1f}", "mm", "p h / GSD", "")
row("P1: N for Q = 1 at 665 nm, and D", f"{N_q1:.2f} / {f10/N_q1:.1f}", "- / mm", "N = p/lambda", "")
row("P1: image line for 273.5 km swath", f"{273.535e3/10*P_MM:.1f}", "mm", "", "")
# P5: two thin lenses
pf1, pf2, pd = 100.0, 50.0, 30.0
M5 = Lm(pf2) @ T(pd) @ Lm(pf1)
R["P5"] = dict(efl=-1 / M5[1, 0], bfd=-M5[0, 0] / M5[1, 0])
row("P5: two lenses 100/50 mm, 30 mm apart: EFL / BFD", f"{-1/M5[1,0]:.2f} / {-M5[0,0]/M5[1,0]:.2f}", "mm", "matrices", f"closed form {pf1*pf2/(pf1+pf2-pd):.2f} / {pf2*(pf1-pd)/(pf1+pf2-pd):.2f}")
# P7: TriScape100 vs EOSAT-1
ts_f, ts_D = 580.0, 95.0
R["P7"] = dict(ts_gsd_513=513e3 * 5.5e-6 / 0.580, ts_swath_513=2 * 513 * math.tan(math.atan(4096 * 5.5e-3 / 2 / ts_f)),
               ts_N=ts_f / ts_D, signal_ratio=(N / (ts_f / ts_D)) ** 2)
row("P7: TriScape100 GSD / swath at 513 km", f"{R['P7']['ts_gsd_513']:.2f} / {R['P7']['ts_swath_513']:.1f}", "m / km", "SIMERA-TS100 optics", "")
row("P7: TriScape100 f-number; signal per pixel relative to EOSAT-1", f"{ts_f/ts_D:.2f} / {R['P7']['signal_ratio']:.3f}", "", "(2.8/6.1)^2", "")

# Packaging against the TriScape100 envelope (176.5 x 98.3 x 98.3 mm, SIMERA-TS100)
ENV_L, ENV_W = 176.5, 98.3
R["packaging"] = dict(length_left_mm=ENV_L - (d + bfd), width_margin_L1_mm=ENV_W - ca_L1)
row("Envelope length left after the 112.5 mm paraxial track", f"{ENV_L-(d+bfd):.1f}", "mm", "176.5 mm envelope", "baffle, FPA, cooler, electronics")
row("Envelope width minus group-1 clear aperture", f"{ENV_W-ca_L1:.1f}", "mm", "98.3 mm", "barrel walls and mounts")
# SpaceCDF size_optical_imager aperture criteria at EOSAT-1's GSD (Section 3.1)
gsd = H_KM * 1e3 * P_MM * 1e-3 / (F_MM * 1e-3)
R["spacecdf_apertures"] = dict(f_over_8_mm=F_MM / 8, diffraction_mm=1.22 * 0.55e-6 * H_KM * 1e3 / gsd * 1e3)
row("SpaceCDF aperture criteria: f/8 / 1.22 lambda h / GSD (550 nm)", f"{F_MM/8:.2f} / {1.22*0.55e-6*H_KM*1e3/gsd*1e3:.2f}", "mm", "size_optical_imager", "radiometric need is 30.2 mm")

with open(HERE / "ch03_first_order.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2, default=float)
print("| Quantity | Value | Unit | Inputs | Check |")
print("|---|---|---|---|---|")
for r_ in rows:
    print("| " + " | ".join(str(x) for x in r_) + " |")
