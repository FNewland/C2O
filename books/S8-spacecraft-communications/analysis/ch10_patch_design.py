"""S8 Ch 10: the EOSAT-1 S-band microstrip patch (E1) by two methods.

(1) Closed-form (Hammerstad fringing) design: W, eps_eff, dL, L at 2200 MHz.
(2) Transmission-line model: two radiating slots (self conductance by the exact
    slot integral, mutual conductance, slot susceptance) joined by a lossy
    microstrip line of length L; resonance found from the input admittance.
    This is the second method for the resonant frequency and the source of the
    edge resistance, inset depth, bandwidth and efficiency.
(3) Square patch needed for dual-feed circular polarisation.
(4) Two-slot (cavity) radiation patterns, directivity, and the E2 cos^q model.
(5) Thermal drift of the resonance.
Writes ch10_patch_design.json and ch10_patch_patterns.npz.
"""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import j0

C = 299792458.0; ETA = 376.730313668
ER, H = 3.55, 1.524e-3           # E1: RO4003C design eps_r, thickness
TAND = 0.0027                    # [ASSUMPTION] loss tangent of the laminate class at 2-10 GHz
SIGMA_CU = 5.8e7                 # copper conductivity, S/m
F_DL, F_UL = 2200e6, 2025e6      # ttc.yaml
Z0 = 50.0


def eeff_of(W, er=ER, h=H):
    return (er + 1) / 2 + (er - 1) / 2 * (1 + 12 * h / W) ** -0.5


def dL_of(W, ee, h=H):
    return 0.412 * h * ((ee + 0.3) * (W / h + 0.264)) / ((ee - 0.258) * (W / h + 0.8))


def closed_form(f, er=ER, h=H):
    W = C / (2 * f) * np.sqrt(2 / (er + 1))
    ee = eeff_of(W, er, h); dL = dL_of(W, ee, h)
    L = C / (2 * f * np.sqrt(ee)) - 2 * dL
    return W, ee, dL, L


def f_res_closed(W, L, er=ER, h=H):
    ee = eeff_of(W, er, h); dL = dL_of(W, ee, h)
    return C / (2 * (L + 2 * dL) * np.sqrt(ee))


def slot_G1(W, f):
    k0 = 2 * np.pi * f / C
    fn = lambda t: (np.sin(k0 * W / 2 * np.cos(t)) / np.cos(t)) ** 2 * np.sin(t) ** 3 if abs(np.cos(t)) > 1e-12 else (k0 * W / 2) ** 2 * np.sin(t) ** 3
    return quad(fn, 0, np.pi, limit=200)[0] / (120 * np.pi ** 2)


def slot_G12(W, L, f):
    k0 = 2 * np.pi * f / C
    fn = lambda t: ((np.sin(k0 * W / 2 * np.cos(t)) / np.cos(t)) ** 2 if abs(np.cos(t)) > 1e-12 else (k0 * W / 2) ** 2) * j0(k0 * L * np.sin(t)) * np.sin(t) ** 3
    return quad(fn, 0, np.pi, limit=200)[0] / (120 * np.pi ** 2)


def slot_B1(W, f, h=H):
    lam = C / f; k0 = 2 * np.pi / lam
    return W / (120 * lam) * (1 - 0.636 * np.log(k0 * h))


def microstrip_Z0(W, ee, h=H):
    """Wheeler/Hammerstad wide-strip characteristic impedance (W/h > 1)."""
    u = W / h
    return ETA / (np.sqrt(ee) * (u + 1.393 + 0.667 * np.log(u + 1.444)))


def tl_input(W, L, f, inset=0.0, er=ER, tand=TAND, h=H, mutual=True):
    """Input impedance at a point `inset` from one radiating edge (0 = edge)."""
    ee = eeff_of(W, er, h)
    Zc = microstrip_Z0(W, ee, h)
    G1 = slot_G1(W, f); B1 = slot_B1(W, f, h)
    G12 = slot_G12(W, L, f) if mutual else 0.0
    Ys = (G1 + G12) + 1j * B1          # each slot, mutual coupling lumped into G
    lam0 = C / f; beta = 2 * np.pi * np.sqrt(ee) / lam0
    ad = np.pi * np.sqrt(ee) / lam0 * tand * (ee - 1) * er / ((er - 1) * ee) if er > 1 else 0.0
    Rs = np.sqrt(np.pi * f * 4e-7 * np.pi / SIGMA_CU)
    ac = Rs / (Zc * W)
    gam = (ac + ad) + 1j * beta

    def zline(ZL, l):
        t = np.tanh(gam * l)
        return Zc * (ZL + Zc * t) / (Zc + ZL * t)
    Zs = 1 / Ys
    Za = zline(Zs, L - inset)          # far slot seen through L - inset
    Zb = zline(Zs, inset)              # near slot seen through inset
    return 1 / (1 / Za + 1 / Zb)


def efficiency(W, L, f, inset, **kw):
    """Fraction of input power delivered to the two slot conductances (radiated)."""
    zin = tl_input(W, L, f, inset, **kw); zin_ll = tl_input(W, L, f, inset, tand=0.0, **kw) if 'tand' not in kw else zin
    return None


def find_res(W, L, inset=0.0, lo=1.9e9, hi=2.5e9, **kw):
    """Frequency of maximum input resistance (parallel resonance) at the edge."""
    fs = np.linspace(lo, hi, 601)
    R = np.array([tl_input(W, L, f, inset, **kw).real for f in fs])
    i = np.argmax(R)
    fs2 = np.linspace(fs[max(i - 2, 0)], fs[min(i + 2, len(fs) - 1)], 401)
    R2 = np.array([tl_input(W, L, f, inset, **kw).real for f in fs2])
    j = np.argmax(R2)
    return fs2[j], R2[j]


def inset_for(W, L, f, target=Z0, **kw):
    g = lambda y: tl_input(W, L, f, y, **kw).real - target
    return brentq(g, 1e-5, L / 2 * 0.95)


def vswr_bw(W, L, inset, f0, z0=Z0, span=0.15, n=1201, **kw):
    fs = np.linspace(f0 * (1 - span), f0 * (1 + span), n)
    v = []
    for f in fs:
        z = tl_input(W, L, f, inset, **kw); g = abs((z - z0) / (z + z0)); v.append((1 + g) / (1 - g))
    v = np.array(v); ok = fs[v <= 2.0]
    return (ok.max() - ok.min()) if len(ok) else 0.0, fs, v


def rad_eff(W, L, f, inset):
    """Radiation efficiency: input power with all losses against power into the
    slot conductances, computed by voltage transfer along the lossy line."""
    ee = eeff_of(W, ER, H); Zc = microstrip_Z0(W, ee, H)
    G1 = slot_G1(W, f); B1 = slot_B1(W, f); G12 = slot_G12(W, L, f)
    Ys = (G1 + G12) + 1j * B1
    lam0 = C / f; beta = 2 * np.pi * np.sqrt(ee) / lam0
    ad = np.pi * np.sqrt(ee) / lam0 * TAND * (ee - 1) * ER / ((ER - 1) * ee)
    Rs = np.sqrt(np.pi * f * 4e-7 * np.pi / SIGMA_CU); ac = Rs / (Zc * W)
    gam = (ac + ad) + 1j * beta
    def branch(l):
        # voltage at feed V=1; load Ys at distance l; line ABCD
        A = np.cosh(gam * l); B = Zc * np.sinh(gam * l); Cc = np.sinh(gam * l) / Zc; D = A
        ZL = 1 / Ys
        Iin = (Cc * ZL + D) / (A * ZL + B)       # current into branch for V=1
        # load voltage: V_in = A V_L + B I_L, I_L = V_L / ZL
        VL = 1.0 / (A + B / ZL)
        return Iin, abs(VL) ** 2 * (G1 + G12) / 2
    I1, P1 = branch(L - inset); I2, P2 = branch(inset)
    Pin = 0.5 * np.real(np.conj(I1 + I2))
    return (P1 + P2) / Pin


def patterns(W, L, f, ee):
    """Two-slot model over an infinite ground plane: E-plane and H-plane power
    patterns and the hemispherical directivity (numerical integration)."""
    k0 = 2 * np.pi * f / C
    Le = L + 2 * dL_of(W, ee)
    th = np.linspace(0, np.pi / 2, 1801); ph = np.linspace(0, 2 * np.pi, 721)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    # slot pair along x (resonant length L along x), width W along y
    X = k0 * H / 2 * np.sin(TH) * np.cos(PH)
    Z = k0 * W / 2 * np.cos(TH)
    sinc = lambda a: np.sinc(a / np.pi)
    # field of the pair of slots (H-plane factor uses k0 W/2 sin(th) sin(ph))
    Y = k0 * W / 2 * np.sin(TH) * np.sin(PH)
    AF = np.cos(k0 * Le / 2 * np.sin(TH) * np.cos(PH))
    Eth = sinc(Y) * AF * np.cos(PH)
    Eph = -sinc(Y) * AF * np.cos(TH) * np.sin(PH)
    U = np.abs(Eth) ** 2 + np.abs(Eph) ** 2
    dth = th[1] - th[0]; dph = ph[1] - ph[0]
    P = np.sum(U * np.sin(TH)) * dth * dph
    D = 4 * np.pi * U / P
    iE = 0; iH = np.argmin(abs(ph - np.pi / 2))
    return th, D[:, iE], D[:, iH], D.max()


if __name__ == '__main__':
    out = {}
    W, ee, dL, L = closed_form(F_DL)
    out['W_mm'] = W * 1e3; out['eeff'] = ee; out['dL_mm'] = dL * 1e3; out['L_mm'] = L * 1e3
    out['lambda0_mm'] = C / F_DL * 1e3; out['lambda_g_mm'] = C / F_DL / np.sqrt(ee) * 1e3
    out['f_res_closed_check_MHz'] = f_res_closed(W, L) / 1e6
    # transmission-line model, second method
    fr, Redge = find_res(W, L)
    out['tl_f_res_MHz'] = fr / 1e6; out['tl_R_edge_ohm'] = Redge
    out['tl_vs_closed_pct'] = 100 * (fr - F_DL) / F_DL
    G1 = slot_G1(W, F_DL); G12 = slot_G12(W, L, F_DL)
    out['G1_mS'] = G1 * 1e3; out['G12_mS'] = G12 * 1e3
    out['R_edge_simple_ohm'] = 1 / (2 * (G1 + G12))
    out['G1_narrow_slot_mS'] = (W / (C / F_DL)) ** 2 / 90 * 1e3     # small-W limit of the slot integral
    y0 = inset_for(W, L, fr)
    out['inset_mm'] = y0 * 1e3
    out['inset_cos2_check_mm'] = L / np.pi * np.arccos(np.sqrt(Z0 / Redge)) * 1e3
    bw, fs, v = vswr_bw(W, L, y0, fr)
    out['bw_vswr2_MHz'] = bw / 1e6; out['bw_vswr2_pct'] = 100 * bw / fr
    np.savez(Path(__file__).with_name('ch10_patch_vswr.npz'), f=fs, vswr=v)
    out['rad_eff'] = rad_eff(W, L, fr, y0)
    out['rad_eff_dB'] = 10 * np.log10(out['rad_eff'])
    # second route: Q budget. Q_t from the 2:1 bandwidth, Q_d = 1/tan d, Q_c = h sqrt(pi f mu0 sigma)
    Qt = 1 / (bw / fr * np.sqrt(2)); Qd = 1 / TAND; Qc = H * np.sqrt(np.pi * fr * 4e-7 * np.pi * SIGMA_CU)
    out['Q_total'] = Qt; out['Q_d'] = Qd; out['Q_c'] = Qc
    out['rad_eff_Q_route'] = 1 - Qt / Qd - Qt / Qc
    # the uplink: VSWR and mismatch at 2025 MHz for a patch tuned to 2200 MHz
    z = tl_input(W, L, F_UL, y0); g = abs((z - Z0) / (z + Z0))
    out['vswr_at_2025'] = (1 + g) / (1 - g); out['mismatch_at_2025_dB'] = -10 * np.log10(1 - g ** 2)
    out['band_separation_pct'] = 100 * (F_DL - F_UL) / ((F_DL + F_UL) / 2)
    # the orthogonal mode of the 45.2 x 35.8 mm patch
    out['orthogonal_mode_MHz'] = f_res_closed(L, W) / 1e6 if False else f_res_closed(L, W) / 1e6
    # square patch for dual-feed CP: W = L and resonance at 2200 MHz
    sq = brentq(lambda a: f_res_closed(a, a) - F_DL, 0.02, 0.06)
    out['square_side_mm'] = sq * 1e3
    out['square_eeff'] = eeff_of(sq)
    frs, Rs_ = find_res(sq, sq)
    out['square_tl_f_res_MHz'] = frs / 1e6; out['square_R_edge_ohm'] = Rs_
    ysq = inset_for(sq, sq, frs); out['square_inset_mm'] = ysq * 1e3
    bws, fs2, v2 = vswr_bw(sq, sq, ysq, frs)
    out['square_bw_vswr2_MHz'] = bws / 1e6; out['square_bw_pct'] = 100 * bws / frs
    out['square_rad_eff'] = rad_eff(sq, sq, frs, ysq)
    zs = tl_input(sq, sq, F_UL, ysq); gs = abs((zs - Z0) / (zs + Z0))
    out['square_vswr_2025'] = (1 + gs) / (1 - gs); out['square_mismatch_2025_dB'] = -10 * np.log10(1 - gs ** 2)
    # thicker / air-spaced substrate needed to cover 2025-2200 at VSWR 2
    res = {}
    for hh in (1.524e-3, 3.048e-3, 6.0e-3):
        a = brentq(lambda s: f_res_closed(s, s, ER, hh) - 2112.5e6, 0.02, 0.06)
        fr_ = find_res(a, a, h=hh, lo=1.7e9, hi=2.6e9)[0]
        yy = brentq(lambda y: tl_input(a, a, fr_, y, h=hh).real - Z0, 1e-5, a / 2 * 0.95)
        b, _, _ = vswr_bw(a, a, yy, fr_, h=hh, span=0.2)
        res[f'{hh*1e3:.3f}mm'] = dict(side_mm=a * 1e3, f_res_MHz=fr_ / 1e6, bw_MHz=b / 1e6)
    out['substrate_thickness_study'] = res
    # patterns and directivity of the square patch
    th, DE, DH, Dmax = patterns(sq, sq, F_DL, eeff_of(sq))
    out['two_slot_Dmax_dBi'] = 10 * np.log10(Dmax)
    iE = np.argmin(abs(DE / DE[0] - 0.5)); iH = np.argmin(abs(DH / DH[0] - 0.5))
    out['hpbw_E_deg'] = 2 * np.degrees(th[iE]); out['hpbw_H_deg'] = 2 * np.degrees(th[iH])
    # E2 cos^q model for comparison
    q = 10 ** 0.65 / 2 - 1
    out['E2_q'] = q; out['E2_hpbw_deg'] = 2 * np.degrees(np.arccos(0.5 ** (1 / q)))
    out['realised_boresight_dBic_est'] = 10 * np.log10(Dmax * out['square_rad_eff'])
    np.savez(Path(__file__).with_name('ch10_patch_patterns.npz'), th=th, DE=DE, DH=DH, q=q)
    # thermal drift: f ~ 1/(L_eff sqrt(eeff)); TCer and CTE assumed
    TCER = 40e-6; CTE = 11e-6
    dT = np.array([-40.0, 80.0]) - 20.0
    def fT(dt):
        er = ER * (1 + TCER * dt); a = sq * (1 + CTE * dt)
        return f_res_closed(a, a, er)
    f20 = fT(0.0)
    out['TCer_ppmK_assumed'] = TCER * 1e6; out['CTE_ppmK_assumed'] = CTE * 1e6
    out['df_minus40_MHz'] = (fT(dT[0]) - f20) / 1e6; out['df_plus80_MHz'] = (fT(dT[1]) - f20) / 1e6
    out['df_ppm_per_K'] = (fT(1.0) - f20) / f20 * 1e6
    Path(__file__).with_name('ch10_patch_design.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
