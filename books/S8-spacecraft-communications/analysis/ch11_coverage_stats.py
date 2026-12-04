"""S8 Ch 11: blockage by the deployed wings and the interference ripple period.

(1) Geometric blockage: rays from each patch phase centre intersected with the
    two wing rectangles (0.418 m outward along +-Y from the +-Y faces, 0.342 m
    along t(a) = -sin(a) x + cos(a) z, centred on (0, +-0.113, 0) [ASSUMPTION, as
    Chapter 9]) for drive angles 0..90 deg; fraction of the patch's forward
    hemisphere and gain-weighted fraction of its radiated power that is blocked.
(2) Ripple: number of splitter nulls round the X-Y equator and the mean lobe
    spacing, against 2 d / lambda from the patch separation.
"""
import json
import warnings
warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np
import ch11_two_patch as tp

BUS_Y = 0.113


def wing_hits(origin, dirs, drive_deg, root_z=0.0):
    a = np.radians(drive_deg)
    t = np.array([-np.sin(a), 0.0, np.cos(a)]); nrm = np.array([np.cos(a), 0.0, np.sin(a)])
    hit = np.zeros(len(dirs), bool)
    for s in (1, -1):
        c0 = np.array([0.0, s * BUS_Y, root_z])          # root-line centre
        denom = dirs @ nrm
        with np.errstate(divide='ignore', invalid='ignore'):
            lam = ((c0 - origin) @ nrm) / denom
        p = origin[None, :] + lam[:, None] * dirs
        rel = p - c0[None, :]
        along_t = rel @ t; along_y = s * rel[:, 1]
        ok = (lam > 1e-6) & (np.abs(along_t) <= 0.171) & (along_y >= 0) & (along_y <= 0.418)
        hit |= ok
    return hit


if __name__ == '__main__':
    TH, PH, r = tp.grid(361, 720)
    rr = r.reshape(-1, 3); w = np.sin(TH).ravel()
    out = {}
    for root_z, tag in ((0.0, 'root_centre'),):
        res = {}
        for drive in (0, 30, 60, 90):
            row = {}
            for name in ('zenith', 'nadir'):
                P = tp.PATCHES[name]
                bore = P['R'][2]                                  # local z in body frame (row 3 of R)
                fwd = rr @ bore > 0
                hit = wing_hits(P['pos'], rr, drive, root_z)
                thl = np.arccos(np.clip(rr @ bore, -1, 1))
                g = tp.elem_gain(thl)
                row[name] = dict(frac_forward_blocked=float((w * (hit & fwd)).sum() / (w * fwd).sum()),
                                 frac_power_blocked=float((w * g * hit).sum() / (w * g).sum()))
            res[drive] = row
        out[tag] = res
    # ripple round the equator (theta = 90 deg) in the splitter map
    ph = np.linspace(-np.pi, np.pi, 7200, endpoint=False)
    re = np.stack([np.cos(ph), np.sin(ph), np.zeros_like(ph)], -1)
    _, _, _, Gsp, _ = tp.gains(re)
    gdb = 10 * np.log10(np.maximum(Gsp, 1e-15))
    mins = np.where((gdb < np.roll(gdb, 1)) & (gdb < np.roll(gdb, -1)) & (gdb < -20))[0]
    out['equator_nulls_below_m20'] = int(len(mins))
    out['equator_null_depth_min_dBi'] = float(gdb.min())
    d = tp.PATCHES['zenith']['pos'] - tp.PATCHES['nadir']['pos']
    dxy = np.linalg.norm(d[:2]); lam = tp.C / tp.F
    out['separation_xy_m'] = float(dxy)
    out['separation_xy_lambda'] = float(dxy / lam)
    out['wing_size_lambda'] = [0.418 / lam, 0.342 / lam]
    # overhead pass length: Earth-central half-angle at 5 deg elevation, period on a sphere
    eta = np.degrees(np.arcsin(6371.0 * np.cos(np.radians(5)) / 6884.0)); lam_c = 90 - 5 - eta
    T = 2 * np.pi * np.sqrt(6884.0 ** 3 / 398600.4418)
    out['central_half_angle_5deg'] = float(lam_c); out['overhead_pass_s_closed_form'] = float(2 * lam_c / 360 * T)
    # path difference sweeps +-dxy round the equator (2*2*dxy/lam nulls) and the two
    # oppositely facing RHCP patches add a polarisation phase of 2 phi (2 more nulls)
    out['expected_nulls_path'] = float(2 * 2 * dxy / lam)
    out['expected_nulls_total'] = float(2 * 2 * dxy / lam + 2)
    # along a meridian containing the separation (phi of d_xy), nulls from z-separation
    phd = np.arctan2(d[1], d[0])
    th = np.linspace(0.01, np.pi - 0.01, 7200)
    rm = np.stack([np.sin(th) * np.cos(phd), np.sin(th) * np.sin(phd), np.cos(th)], -1)
    _, _, _, Gm, _ = tp.gains(rm)
    gm = 10 * np.log10(np.maximum(Gm, 1e-15))
    belt = np.abs(th - np.pi / 2) < np.radians(30)
    gb = gm[belt]
    nm = np.where((gb < np.roll(gb, 1)) & (gb < np.roll(gb, -1)))[0]
    out['meridian_belt_minima'] = int(len(nm))
    out['meridian_lobe_spacing_deg_expected'] = float(np.degrees(lam / abs(d[2])))
    Path(__file__).with_name('ch11_coverage_stats.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
