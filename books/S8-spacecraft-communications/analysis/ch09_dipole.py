"""S8 Ch 9: half-wave dipole for the EOSAT-1 UHF beacon (437.5 MHz).

Computes wavelength and arm length, the induced-EMF (Carter) impedance of a
centre-fed dipole, a thin-wire MoM sweep of impedance against length, the
directivity of the isolated dipole, the resonant length and the VSWR bandwidth.
Run: python3 ch09_dipole.py   (writes ch09_dipole.json)
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.special import sici
sys.path.insert(0, str(Path(__file__).parent))
import ch09_mom as mom

F = 437.5e6                      # ttc.yaml beacon.dl_freq_mhz
LAM = mom.C0 / F
TAPE_W = 5.0e-3                  # [ASSUMPTION] tape-spring width 5 mm
A_EQ = TAPE_W / 4                # equivalent radius of a thin flat strip
ARM = 0.170                      # geometry.yaml uhf_dipole length_m (read as arm, E8)
GAP = 0.003                      # feed gap so tip-to-tip = 0.343 m (E8)
L_TT = 2 * ARM + GAP


def carter(L, a, lam):
    """Induced-EMF impedance referred to the input terminals (sinusoidal current)."""
    k = 2 * np.pi / lam; kl = k * L; eta = mom.ETA0; g = 0.5772156649
    si1, ci1 = sici(kl); si2, ci2 = sici(2 * kl); _, cia = sici(2 * k * a**2 / L)
    _, cih = sici(kl / 2) if False else (None, None)
    R = eta / (2 * np.pi) * (g + np.log(kl) - ci1 + 0.5 * np.sin(kl) * (si2 - 2 * si1)
                             + 0.5 * np.cos(kl) * (g + np.log(kl / 2) + ci2 - 2 * ci1))
    X = eta / (4 * np.pi) * (2 * si1 + np.cos(kl) * (2 * si1 - si2)
                             - np.sin(kl) * (2 * ci1 - ci2 - cia))
    s2 = np.sin(kl / 2)**2
    return (R + 1j * X) / s2


def mom_dipole(L, a, f, nseg=41, centre=(0, 0, 0), axis=(0, 1, 0)):
    m = mom.WireModel()
    c = np.asarray(centre, float); ax = np.asarray(axis, float)
    nseg = nseg + (nseg % 2)            # even, so a node sits at the centre
    ids = m.add_wire(c - ax * L / 2, c + ax * L / 2, nseg, a)
    feed = ids[nseg // 2]
    return m, feed


def solve_dipole(L, a, f, nseg=40):
    m, feed = mom_dipole(L, a, f, nseg)
    return mom.solve(m, f, [(feed, 1.0)])


def vswr(z, z0):
    g = abs((z - z0) / (z + z0)); return (1 + g) / (1 - g), g


if __name__ == '__main__':
    out = {}
    out['lambda_m'] = LAM
    out['quarter_wave_m'] = LAM / 4
    out['half_wave_m'] = LAM / 2
    out['tip_to_tip_m'] = L_TT
    out['a_eq_mm'] = A_EQ * 1e3
    out['L_over_a'] = L_TT / A_EQ
    zc = carter(LAM / 2, A_EQ, LAM)
    out['carter_half_wave_ohm'] = [zc.real, zc.imag]
    zc_thin = carter(LAM / 2, 1e-6 * LAM, LAM)
    out['carter_half_wave_thin_ohm'] = [zc_thin.real, zc_thin.imag]
    # convergence at L_TT
    conv = {}
    for n in (20, 40, 80):
        s = solve_dipole(L_TT, A_EQ, F, n)
        conv[n] = [s.Zin[0].real, s.Zin[0].imag]
    out['mom_convergence_Ltt'] = conv
    # sweep length
    Ls = np.linspace(0.40, 0.56, 33) * LAM
    zm, zcs = [], []
    for L in Ls:
        s = solve_dipole(L, A_EQ, F, 40); zm.append(s.Zin[0])
        zcs.append(carter(L, A_EQ, LAM))
    zm = np.array(zm); zcs = np.array(zcs)
    np.savez(Path(__file__).with_name('ch09_dipole_sweep.npz'), L=Ls, zm=zm, zc=zcs, lam=LAM)
    # resonant length (X = 0) by interpolation
    def zero(L, x):
        i = np.where(np.sign(x[:-1]) != np.sign(x[1:]))[0][0]
        return L[i] - x[i] * (L[i + 1] - L[i]) / (x[i + 1] - x[i]), i
    Lr_m, i = zero(Ls, zm.imag)
    Lr_c, _ = zero(Ls, zcs.imag)
    out['resonant_length_mom_m'] = Lr_m
    out['resonant_length_mom_over_lambda'] = Lr_m / LAM
    out['resonant_length_carter_m'] = Lr_c
    s = solve_dipole(Lr_m, A_EQ, F, 40)
    out['R_at_resonance_mom_ohm'] = s.Zin[0].real
    s = solve_dipole(L_TT, A_EQ, F, 40)
    zin = s.Zin[0]
    out['Zin_Ltt_mom_ohm'] = [zin.real, zin.imag]
    TH, PH, D, Prad, *_ = mom.pattern_grid(s, 91, 72)
    out['D_max_dBi_Ltt'] = 10 * np.log10(D.max())
    out['Prad_over_Pin'] = Prad / s.Pin
    # Hertzian limit check: very short dipole directivity 1.5 (1.76 dBi)
    ss = solve_dipole(0.05 * LAM, A_EQ / 5, F, 20)
    _, _, Ds, Prs, *_ = mom.pattern_grid(ss, 91, 36)
    out['D_short_dipole_dBi'] = 10 * np.log10(Ds.max())
    out['short_Prad_over_Pin'] = Prs / ss.Pin
    # mismatch of the as-configured length to a 50 ohm feed directly and via 73 ohm reference
    v50, g50 = vswr(zin, 50.0)
    out['vswr_50_Ltt'] = v50
    out['mismatch_loss_50_Ltt_dB'] = -10 * np.log10(1 - g50**2)
    # trimmed to resonance, matched by a 1:1 balun into 50 ohm (no transformer)
    s_r = solve_dipole(Lr_m, A_EQ, F, 40)
    v, g = vswr(s_r.Zin[0], 50.0)
    out['vswr_50_resonant'] = v
    out['mismatch_loss_50_resonant_dB'] = -10 * np.log10(1 - g**2)
    # 2:1 VSWR bandwidth of the resonant dipole referred to its own resonant R
    fs = np.linspace(0.85, 1.15, 61) * F
    Rr = s_r.Zin[0].real
    vs = []
    for f in fs:
        sf = solve_dipole(Lr_m, A_EQ, f, 40)
        vs.append(vswr(sf.Zin[0], Rr)[0])
    vs = np.array(vs)
    ok = fs[vs <= 2.0]
    out['bw_vswr2_MHz'] = (ok.max() - ok.min()) / 1e6
    out['bw_vswr2_fraction'] = (ok.max() - ok.min()) / F
    # band 435-438 MHz edges at the as-built length
    for fe in (435e6, 438e6):
        sf = solve_dipole(L_TT, A_EQ, fe, 40)
        out[f'Zin_Ltt_{fe/1e6:.0f}MHz'] = [sf.Zin[0].real, sf.Zin[0].imag]
    # junction-free two-wire benchmark: 2-element Yagi, driven 0.47 lam, reflector 0.50 lam, 0.15 lam
    my = mom.WireModel(); lam = 1.0; fy = mom.C0 / lam
    ids = my.add_wire((0, -0.235, 0), (0, 0.235, 0), 40, 1e-3)
    my.add_wire((0.15, -0.25, 0), (0.15, 0.25, 0), 40, 1e-3)
    sy = mom.solve(my, fy, [(ids[20], 1.0)])
    _, _, Dy, Py, *_ = mom.pattern_grid(sy, 91, 180)
    def gdir(sol, v, P):
        th = np.arccos(v[2]); ph = np.arctan2(v[1], v[0])
        Et, Ep = mom.far_field(sol, np.array([th]), np.array([ph]))
        return 10 * np.log10(4 * np.pi * (abs(Et[0])**2 + abs(Ep[0])**2) / (2 * mom.ETA0) / P)
    out['yagi_forward_dBi'] = gdir(sy, [-1, 0, 0], Py)
    out['yagi_back_dBi'] = gdir(sy, [1, 0, 0], Py)
    out['yagi_Prad_over_Pin'] = Py / sy.Pin
    # half-wave pattern half-power beamwidth (closed form)
    th = np.linspace(1e-6, np.pi / 2, 200001)
    g = (np.cos(np.pi / 2 * np.cos(th)) / np.sin(th))**2
    th3 = th[np.argmin(abs(g - 0.5))]
    out['hpbw_half_wave_deg'] = 2 * (90 - np.degrees(th3))
    # monopole over an infinite plane by image theory
    out['monopole_Z_ohm'] = [zc.real / 2, zc.imag / 2]
    out['monopole_D'] = 2 * 1.6409; out['monopole_D_dBi'] = 10 * np.log10(2 * 1.6409)
    out['carter_resonance_over_lambda'] = Lr_c / LAM
    out['shortening_factor_mom'] = Lr_m / (LAM / 2)
    # radiation Q from the 2:1 bandwidth, BW = (S-1)/(Q sqrt S)
    out['Q_from_bw'] = (2 - 1) / (out['bw_vswr2_fraction'] * np.sqrt(2))
    # dipole 0.095 lam over an infinite plane: driven pair (+V, -V) 2h apart
    h = 0.065; mi = mom.WireModel()
    i1 = mi.add_wire((-h, -Lr_m / 2, 0), (-h, Lr_m / 2, 0), 40, A_EQ)
    i2 = mi.add_wire((h, -Lr_m / 2, 0), (h, Lr_m / 2, 0), 40, A_EQ)
    si = mom.solve(mi, F, [(i1[20], 1.0), (i2[20], -1.0)])
    _, _, Di, Pi, *_ = mom.pattern_grid(si, 91, 180)
    out['over_plane_h_over_lambda'] = h / LAM
    out['over_plane_Zin_ohm'] = [si.Zin[0].real, si.Zin[0].imag]
    out['over_plane_broadside_dBi'] = gdir(si, [-1, 0, 0], Pi) + 10 * np.log10(2)
    # trim needed
    out['trim_per_arm_mm'] = (L_TT - Lr_m) / 2 * 1e3
    Path(__file__).with_name('ch09_dipole.json').write_text(json.dumps(out, indent=1, default=float))
    for k_, v_ in out.items():
        print(f'{k_:34s} {v_}')
