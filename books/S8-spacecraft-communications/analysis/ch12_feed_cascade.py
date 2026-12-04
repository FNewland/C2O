"""S8 Ch 12: the EOSAT-1 S-band feed chain as an S-parameter cascade (E4, E10).

Chain (transmit direction): transceiver output (source, VSWR 1.3) -> SMA ->
0.3 m low-loss coax -> SMA -> SPDT switch (0.5 dB, VSWR 1.2) -> patch (VSWR 1.5).
Values marked [ASSUMPTION] stand in for datasheets not yet cited (E10).
Two cascade methods are used: wave-cascading T-matrices and ABCD matrices with
50 ohm conversion.  Mismatch interactions are explored by Monte Carlo over the
unknown phases of the reflections (electrical lengths between them).
Writes ch12_feed_cascade.json and ch12_feed_mc.npz.
"""
import json
from pathlib import Path
import numpy as np

F = 2200e6; C = 299792458.0; Z0 = 50.0
rng = np.random.default_rng(20261201)


def db2lin(x):
    return 10 ** (x / 10)


def gam_from_vswr(v):
    return (v - 1) / (v + 1)


def s_line(loss_db, phase_rad):
    a = 10 ** (-loss_db / 20) * np.exp(-1j * phase_rad)
    return np.array([[0, a], [a, 0]], complex)


def s_junction(gamma):
    """Lossless reciprocal discontinuity with real reflection gamma (unitary S)."""
    t = np.sqrt(1 - gamma ** 2)
    return np.array([[gamma, t], [t, -gamma]], complex)


def s_mismatched(loss_db, gamma_in, gamma_out, phase_rad=0.0):
    """Physically consistent mismatched lossy two-port: lossless junction (gamma_in),
    matched lossy line (loss_db, phase), lossless junction (gamma_out)."""
    return cascade_T([s_junction(gamma_in), s_line(loss_db, phase_rad), s_junction(-gamma_out)])


def s2t(S):
    s11, s12, s21, s22 = S[0, 0], S[0, 1], S[1, 0], S[1, 1]
    return np.array([[-(s11 * s22 - s12 * s21) / s21, s11 / s21], [-s22 / s21, 1 / s21]], complex)


def t2s(T):
    t11, t12, t21, t22 = T[0, 0], T[0, 1], T[1, 0], T[1, 1]
    return np.array([[t12 / t22, (t11 * t22 - t12 * t21) / t22], [1 / t22, -t21 / t22]], complex)


def s2abcd(S, z0=Z0):
    s11, s12, s21, s22 = S[0, 0], S[0, 1], S[1, 0], S[1, 1]
    A = ((1 + s11) * (1 - s22) + s12 * s21) / (2 * s21)
    B = z0 * ((1 + s11) * (1 + s22) - s12 * s21) / (2 * s21)
    Cc = ((1 - s11) * (1 - s22) - s12 * s21) / (2 * s21 * z0)
    D = ((1 - s11) * (1 + s22) + s12 * s21) / (2 * s21)
    return np.array([[A, B], [Cc, D]], complex)


def abcd2s(M, z0=Z0):
    A, B, Cc, D = M.ravel()
    den = A + B / z0 + Cc * z0 + D
    return np.array([[(A + B / z0 - Cc * z0 - D) / den, 2 * (A * D - B * Cc) / den],
                     [2 / den, (-A + B / z0 - Cc * z0 + D) / den]], complex)


def cascade_T(blocks):
    T = np.eye(2, dtype=complex)
    for S in blocks:
        T = T @ s2t(S)
    return t2s(T)


def cascade_ABCD(blocks):
    M = np.eye(2, dtype=complex)
    for S in blocks:
        M = M @ s2abcd(S)
    return abcd2s(M)


def delivered_fraction(S, gs, gl):
    """Power delivered to load gl / power available from source gs (transducer gain)."""
    s11, s12, s21, s22 = S[0, 0], S[0, 1], S[1, 0], S[1, 1]
    gin = s11 + s12 * s21 * gl / (1 - s22 * gl)
    return (1 - abs(gs) ** 2) * abs(s21) ** 2 * (1 - abs(gl) ** 2) / (abs(1 - s22 * gl) ** 2 * abs(1 - gs * gin) ** 2)


# chain parameters
G_SRC = gam_from_vswr(1.3)          # [ASSUMPTION] transceiver output VSWR 1.3
G_SW = gam_from_vswr(1.2)           # [ASSUMPTION] switch port VSWR 1.2
G_SMA = gam_from_vswr(1.05)         # [ASSUMPTION] SMA pair VSWR 1.05
G_PATCH = gam_from_vswr(1.5)        # E4
L_COAX = 0.3 * 1.0                  # [ASSUMPTION] 1.0 dB/m at 2.2 GHz, 0.3 m (E10)
L_SMA = 0.1                         # [ASSUMPTION] per mated SMA pair
L_SW = 0.5                          # E3/E4


def chain(phases):
    p = phases
    return [s_mismatched(L_SMA, G_SMA, G_SMA, p[0]), s_line(L_COAX, p[1]),
            s_mismatched(L_SMA, G_SMA, G_SMA, p[2]), s_mismatched(L_SW, G_SW, G_SW, p[3])]


if __name__ == '__main__':
    out = {}
    out['gamma_patch'] = G_PATCH
    out['patch_mismatch_dB'] = -10 * np.log10(1 - G_PATCH ** 2)
    out['vswr_for_0p3dB'] = (1 + np.sqrt(1 - 10 ** (-0.03))) / (1 - np.sqrt(1 - 10 ** (-0.03)))
    out['mismatch_uncertainty_src_patch_dB'] = [20 * np.log10(1 - G_SRC * G_PATCH), 20 * np.log10(1 + G_SRC * G_PATCH)]
    out['dissipative_loss_dB'] = 2 * L_SMA + L_COAX + L_SW
    # nominal: all reflections, zero phases; both cascade methods
    ph0 = np.zeros(4)
    S_T = cascade_T(chain(ph0)); S_A = cascade_ABCD(chain(ph0))
    out['cascade_methods_max_diff'] = float(np.abs(S_T - S_A).max())
    # matched-everything reference: pure dissipative loss
    ref = cascade_T([s_line(L_SMA, 0), s_line(L_COAX, 0), s_line(L_SMA, 0), s_line(L_SW, 0)])
    out['reference_loss_dB'] = -10 * np.log10(abs(ref[1, 0]) ** 2)
    # Monte Carlo over the phases of every block and of the source and load reflections
    N = 20000; loss = np.empty(N)
    for i in range(N):
        ph = rng.uniform(0, 2 * np.pi, 4)
        S = cascade_T(chain(ph))
        gs = G_SRC * np.exp(1j * rng.uniform(0, 2 * np.pi)); gl = G_PATCH * np.exp(1j * rng.uniform(0, 2 * np.pi))
        loss[i] = -10 * np.log10(delivered_fraction(S, gs, gl))
    out['mc_mean_dB'] = float(loss.mean()); out['mc_p95_dB'] = float(np.percentile(loss, 95))
    out['mc_max_dB'] = float(loss.max()); out['mc_min_dB'] = float(loss.min())
    out['mc_feed_plus_mismatch_alloc_dB'] = 0.5 + 0.5 + 0.3
    out['mc_frac_above_alloc'] = float(np.mean(loss > 1.3))
    np.save(Path(__file__).with_name('ch12_feed_mc.npy'), loss)
    # E4 breakdown summary
    out['E4'] = {'coax_and_SMA': 2 * L_SMA + L_COAX, 'switch': L_SW, 'mismatch_alloc': 0.3, 'modem': 0.7,
                 'total': 2 * L_SMA + L_COAX + L_SW + 0.3 + 0.7}
    # receive direction: noise temperature contribution of 1.3 dB of feed loss ahead of the LNA
    Lf = db2lin(2 * L_SMA + L_COAX + L_SW)
    out['feed_noise_K_at_290'] = 290 * (Lf - 1)
    out['E5_front_end_loss_dB'] = 0.5
    # phase of the 0.3 m cable (PTFE, er 2.1 [ASSUMPTION]) and of a 1 mm error
    vf = 1 / np.sqrt(2.1)
    lam = C / F
    out['cable_phase_deg'] = 360 * 0.3 / (vf * lam)
    out['phase_per_mm_deg'] = 360 * 0.001 / (vf * lam)
    Path(__file__).with_name('ch12_feed_cascade.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
