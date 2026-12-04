"""S8 Ch 11: the two EOSAT-1 S-band patches on the body, combined by an ideal
switch (E3) or an equal splitter.

Element model E2: co-polar (RHCP) gain 6.5 dBic x cos^q(theta'), q = 1.2334,
floored at -10 dBi, -10 dBi behind the ground plane.  Each patch radiates
E = sqrt(G) (theta' - j phi') exp(-j phi') / sqrt(2) in its own frame, which is
RHCP about its own boresight; the floor is treated as co-polar (worst case for
interference).  Positions and boresights: geometry.yaml.  Frequency 2200 MHz.
"""
import json
from pathlib import Path
import numpy as np

C = 299792458.0
F = 2200e6
K = 2 * np.pi * F / C
G0 = 10 ** 0.65
Q = G0 / 2 - 1
FLOOR = 0.1
PATCHES = {
    'zenith': dict(pos=np.array([-0.025, 0.0, 0.183]), R=np.eye(3)),
    # nadir patch frame: x' = x, y' = -y, z' = -z (rotation of 180 deg about X)
    'nadir': dict(pos=np.array([0.0, 0.07, -0.183]), R=np.diag([1.0, -1.0, -1.0])),
}


def elem_gain(thp):
    g = np.where(thp < np.pi / 2, G0 * np.cos(np.minimum(thp, np.pi / 2)) ** Q, 0.0)
    return np.maximum(g, FLOOR)


def sph_basis(r):
    x, y, z = r[..., 0], r[..., 1], r[..., 2]
    th = np.arccos(np.clip(z, -1, 1)); ph = np.arctan2(y, x)
    tht = np.stack([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)], -1)
    pht = np.stack([-np.sin(ph), np.cos(ph), np.zeros_like(ph)], -1)
    return th, ph, tht, pht


def patch_field(r, name):
    """Complex field vector (body frame) of one patch in unit directions r (...,3),
    including the path phase from its position."""
    P = PATCHES[name]; R = P['R']           # rows map body -> local: v_local = R @ v_body
    rl = r @ R.T
    thl, phl, thtl, phtl = sph_basis(rl)
    amp = np.sqrt(elem_gain(thl)) / np.sqrt(2)
    El = amp[..., None] * (thtl - 1j * phtl) * np.exp(-1j * phl)[..., None]
    Eb = El @ R                              # back to body: v_body = R.T @ v_local
    phase = np.exp(1j * K * (r @ P['pos']))
    return Eb * phase[..., None]


def rhcp_gain(E, r):
    th, ph, tht, pht = sph_basis(r)
    Et = np.einsum('...k,...k->...', E, tht); Ep = np.einsum('...k,...k->...', E, pht)
    ER = (Et + 1j * Ep) / np.sqrt(2); EL = (Et - 1j * Ep) / np.sqrt(2)
    return np.abs(ER) ** 2, np.abs(EL) ** 2


def grid(nth=721, nph=1440):
    th = np.linspace(0, np.pi, nth); ph = np.linspace(-np.pi, np.pi, nph, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    r = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1)
    return TH, PH, r


def gains(r):
    Ez = patch_field(r, 'zenith'); En = patch_field(r, 'nadir')
    Gz, _ = rhcp_gain(Ez, r); Gn, _ = rhcp_gain(En, r)
    Gs, Gx = rhcp_gain((Ez + En) / np.sqrt(2), r)
    return Gz, Gn, np.maximum(Gz, Gn), Gs, Gx


def sphere_mean(G, TH):
    w = np.sin(TH); return float((G * w).sum() / w.sum())


if __name__ == '__main__':
    TH, PH, r = grid()
    Gz, Gn, Gsw, Gsp, Gx = gains(r)
    out = {}
    out['q'] = Q
    out['separation_m'] = float(np.linalg.norm(PATCHES['zenith']['pos'] - PATCHES['nadir']['pos']))
    out['separation_lambda'] = out['separation_m'] / (C / F)
    out['E2_normalisation'] = sphere_mean(Gz, TH)          # integral G dOmega / 4 pi
    out['single_patch_own_gain_check_dBic'] = 10 * np.log10(Gz.max())
    out['splitter_mean'] = sphere_mean(Gsp, TH)
    out['switch_mean'] = sphere_mean(Gsw, TH)
    out['power_check_splitter_vs_avg'] = out['splitter_mean'] / (0.5 * (sphere_mean(Gz, TH) + sphere_mean(Gn, TH)))
    out['max_cross_pol'] = float(Gx.max())
    out['splitter_peak_dBi'] = 10 * np.log10(Gsp.max())
    out['splitter_boresight_loss_dB'] = 10 * np.log10(Gsw.max() / Gsp[0, 0]) if False else 10 * np.log10(G0 / Gsp[0, :].mean())
    # equatorial belt statistics (|elevation from XY plane| < 10 deg)
    belt = np.abs(TH - np.pi / 2) < np.radians(10)
    out['belt_switch_min_dBi'] = 10 * np.log10(Gsw[belt].min())
    out['belt_splitter_max_dBi'] = 10 * np.log10(Gsp[belt].max())
    out['belt_splitter_min_dBi'] = 10 * np.log10(max(Gsp[belt].min(), 1e-12))
    # gain thresholds over the sphere
    thr = [6, 3, 0, -3, -6, -10, -13, -20, -23, -30, -33.5, -45.5]
    out['exceed_switch'] = {t: sphere_mean((10 * np.log10(Gsw) >= t - 1e-6).astype(float), TH) for t in thr}
    out['exceed_splitter'] = {t: sphere_mean((10 * np.log10(np.maximum(Gsp, 1e-15)) >= t - 1e-6).astype(float), TH) for t in thr}
    out['exceed_single'] = {t: sphere_mean((10 * np.log10(Gn) >= t - 1e-6).astype(float), TH) for t in thr}
    np.savez(Path(__file__).with_name('ch11_gain_maps.npz'), TH=TH, PH=PH, Gsw=Gsw, Gsp=Gsp, Gn=Gn)
    Path(__file__).with_name('ch11_two_patch.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
