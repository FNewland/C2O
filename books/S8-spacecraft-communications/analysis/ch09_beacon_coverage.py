"""S8 Ch 9: UHF beacon coverage and margin with real patterns.

(1) Beacon budget against elevation, rebuilt from ttc.yaml beacon block exactly
    as ttc_basic does (cosec atmosphere below 30 deg, G/T de-rate), with 0 dBi.
(2) Nadir-pointed attitude: worst-case gain over azimuth on the off-nadir cone
    seen at each elevation, for the free dipole, the dipole on the body, and
    the body with wings at drive angles 0/45/90 deg (MoM patterns from
    ch09_body_dipole.py), and the margin that results.
(3) Tumbling: fraction of the sphere (= of random attitudes) above gain
    thresholds for a half-wave dipole and a quadrature turnstile, total gain and
    the RHCP component a circular ground antenna receives.
"""
import json
from pathlib import Path
import numpy as np

H = Path(__file__).parent
RE, ALT = 6371.0, 513.0                 # orbit.yaml
F = 437.5e6; C = 299792458.0
P_W, G_SC = 1.0, 0.0                    # ttc.yaml beacon.rf_power_w, sc_gain_dbi
GT, BPS, CG, REQ = -8.0, 1000.0, 7.5, 9.6
ATM0, POL, IMPL = 0.2, 3.0, 2.0
K_DB = -228.6


def slant(e_deg):
    e = np.radians(e_deg)
    return np.sqrt((RE + ALT)**2 - (RE * np.cos(e))**2) - RE * np.sin(e)


def margin(e_deg, g_sc=G_SC):
    d = slant(e_deg) * 1e3
    fspl = 20 * np.log10(4 * np.pi * d * F / C)
    atm = ATM0 if e_deg >= 30 else ATM0 * np.sin(np.radians(30)) / np.sin(np.radians(e_deg))
    der = 1.5 if e_deg < 10 else (0.5 if e_deg < 30 else 0.0)
    eirp = 10 * np.log10(P_W) + g_sc
    cn0 = eirp - fspl - atm - POL - IMPL + (GT - der) - K_DB
    return cn0 - 10 * np.log10(BPS) - (REQ - CG)


def off_nadir(e_deg):
    return np.degrees(np.arcsin(RE * np.cos(np.radians(e_deg)) / (RE + ALT)))


def load(name):
    d = np.load(H / f'ch09_pattern_{name}.npz')
    return d['TH'], d['PH'], 10 * np.log10(d['D'])


def cone_min(TH, PH, G, eta_deg):
    """Minimum gain over azimuth on the cone at eta from body -Z (nadir)."""
    eta = np.radians(eta_deg)
    az = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    v = np.stack([np.sin(eta) * np.cos(az), np.sin(eta) * np.sin(az), -np.cos(eta) * np.ones_like(az)], 1)
    th = np.arccos(v[:, 2]); ph = np.mod(np.arctan2(v[:, 1], v[:, 0]), 2 * np.pi)
    th_ax = TH[:, 0]; ph_ax = PH[0, :]
    from scipy.interpolate import RegularGridInterpolator
    Gw = np.concatenate([G, G[:, :1]], 1); phw = np.concatenate([ph_ax, [2 * np.pi]])
    f = RegularGridInterpolator((th_ax, phw), Gw)
    return float(f(np.stack([th, ph], 1)).min())


def hw_dipole_gain(th):
    s = np.sin(th); s = np.where(s < 1e-9, 1e-9, s)
    return 1.6409 * (np.cos(np.pi / 2 * np.cos(th)) / s)**2


def sphere_frac(mask, TH):
    w = np.sin(TH); return float((w * mask).sum() / w.sum())


if __name__ == '__main__':
    out = {}
    els = [5, 10, 20, 30, 45, 60, 90]
    out['margin_0dBi'] = {e: margin(e) for e in els}
    out['off_nadir_deg'] = {e: off_nadir(e) for e in els}
    cases = ['s15_g30', 's15_g30_wings', 's15_g30_wings45', 's15_g30_wings90']
    worst = {}
    for c in cases:
        TH, PH, G = load(c)
        rows = {}
        for e in els:
            gmin = cone_min(TH, PH, G, off_nadir(e))
            rows[e] = dict(gmin_dBi=gmin, margin_dB=margin(e, gmin))
        worst[c] = rows
        worst[c]['min_margin_dB'] = min(r['margin_dB'] for r in rows.values())
    out['nadir_attitude'] = worst
    # tumbling statistics, closed-form patterns
    th = np.linspace(0, np.pi, 721); ph = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    # dipole along z
    Gd = hw_dipole_gain(TH)
    # turnstile: two half-wave dipoles along x and y, fed in quadrature, co-located
    # far field of a dipole along unit u: E ~ f(psi) * (component of -u perpendicular to r)
    r = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1)
    tht = np.stack([np.cos(TH) * np.cos(PH), np.cos(TH) * np.sin(PH), -np.sin(TH)], -1)
    pht = np.stack([-np.sin(PH), np.cos(PH), np.zeros_like(PH)], -1)

    def dip(u):
        u = np.asarray(u, float)
        cpsi = (r @ u)
        s = np.sqrt(np.maximum(1 - cpsi**2, 1e-12))
        amp = np.cos(np.pi / 2 * cpsi) / s**2          # f(psi)/sin(psi) times perpendicular projection
        perp = u[None, None, :] - cpsi[..., None] * r
        Et = amp * np.einsum('ijk,ijk->ij', perp, tht)
        Ep = amp * np.einsum('ijk,ijk->ij', perp, pht)
        return Et, Ep
    Ex_t, Ex_p = dip([1, 0, 0]); Ey_t, Ey_p = dip([0, 1, 0])
    Et = Ex_t - 1j * Ey_t; Ep = Ex_p - 1j * Ey_p
    U = np.abs(Et)**2 + np.abs(Ep)**2
    w = np.sin(TH)
    norm = 4 * np.pi / (U * w).sum() / ((th[1] - th[0]) * (ph[1] - ph[0]))
    Gt = U * norm
    # circular components (outward r convention)
    ER = (Et + 1j * Ep) / np.sqrt(2); EL = (Et - 1j * Ep) / np.sqrt(2)
    GR = np.abs(ER)**2 * norm; GL = np.abs(EL)**2 * norm
    # check normalisation of the dipole
    nd = (Gd * w).sum() * (th[1] - th[0]) * (ph[1] - ph[0]) / (4 * np.pi)
    out['check_dipole_norm'] = nd
    out['turnstile_Dmax_dBi'] = 10 * np.log10(Gt.max())
    out['turnstile_axis_RHCP_dBic'] = 10 * np.log10(max(GR[0, 0], GL[0, 0]))
    thr = [0, -3, -6, -10, -15]
    best_sense = GR if GR[0, 0] > GL[0, 0] else GL
    stat = {}
    for t in thr:
        lt = 10**(t / 10)
        stat[t] = dict(dipole_total=sphere_frac(Gd >= lt, TH),
                       dipole_into_circular=sphere_frac(Gd / 2 >= lt, TH),
                       turnstile_total=sphere_frac(Gt >= lt, TH),
                       turnstile_into_circular=sphere_frac(best_sense >= lt, TH))
    out['tumbling_fraction_above'] = stat
    # body-mounted (MoM) total gain fractions
    for c in cases:
        THc, PHc, Gc = load(c)
        out[f'frac_{c}'] = {t: sphere_frac(Gc >= t, THc) for t in thr}
        out[f'frac_{c}_into_circular'] = {t: sphere_frac(Gc - 3.0103 >= t, THc) for t in thr}
    (H / 'ch09_beacon_coverage.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
