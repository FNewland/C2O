"""S8 Ch 9: the EOSAT-1 UHF dipole on the 6U body (wire-grid MoM).

Body: 0.100 x 0.226 x 0.366 m box (geometry.yaml bus.size_m) as a wire grid
(equal-area rule: wire radius = grid spacing / 2 pi).  Dipole centre at
geometry.yaml uhf_dipole position (-0.05, 0, 0.15) moved out by the standoff,
arms along +-Y [EXTENSION X9-1], tip-to-tip 0.343 m (E8).  Optional wings: two
0.418 x 0.342 m plates on the +-Y faces in the Y-Z plane through x = 0 at drive
angle 0 [ASSUMPTION: root line at the face centre, x = 0], joined to the body.
Writes ch09_body_dipole.json and ch09_body_pattern.npz.
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import ch09_mom as mom
import ch09_dipole as dp

BUS = (0.100, 0.226, 0.366)
POS = np.array([-0.05, 0.0, 0.15])


def build(standoff=0.015, spacing=0.03, wings=False, ndip=40, Ltt=dp.L_TT, body=True, drive_deg=0.0):
    m = mom.WireModel()
    if body and wings:
        # x divisions even so a body grid node sits at the centre of each Y face (0, +-0.113, 0)
        m.add_box(BUS, (0, 0, 0), spacing, spacing / (2 * np.pi), n=(4, 8, 12))
    elif body:
        m.add_box(BUS, (0, 0, 0), spacing, spacing / (2 * np.pi))
    if wings:
        # Wing: 0.418 m outward along +-Y, 0.342 m along t(a) = -sin(a) x + cos(a) z
        # (array drive about body Y, geometry.yaml array_drive), centred on the face
        # centre (0, +-0.113, 0) [ASSUMPTION], joined to the body at that one node
        # (the drive shaft); 10 x 12 grid.
        a = np.radians(drive_deg)
        t = np.array([-np.sin(a), 0.0, np.cos(a)])
        for sgn in (+1, -1):
            rc = np.array([0.0, sgn * BUS[1] / 2, 0.0])
            o = rc - t * 0.171
            u = np.array([0.0, sgn * 0.418, 0.0]); v = t * 0.342
            m.add_plate(o, u, v, 10, 12, spacing / (2 * np.pi))
    c = POS + np.array([-standoff, 0, 0])
    ids = m.add_wire(c - np.array([0, Ltt / 2, 0]), c + np.array([0, Ltt / 2, 0]), ndip, dp.A_EQ)
    return m, ids[ndip // 2]


def run(f=dp.F, **kw):
    m, feed = build(**kw)
    s = mom.solve(m, f, [(feed, 1.0)])
    return s


def gains(s):
    TH, PH, D, Prad, Eth, Eph = mom.pattern_grid(s, 61, 120)
    return TH, PH, D, Prad


def dir_gain(s, vec, Prad):
    v = np.asarray(vec, float) / np.linalg.norm(vec)
    th = np.arccos(v[2]); ph = np.arctan2(v[1], v[0])
    Et, Ep = mom.far_field(s, np.array([th]), np.array([ph]))
    U = (abs(Et[0])**2 + abs(Ep[0])**2) / (2 * mom.ETA0)
    return 10 * np.log10(4 * np.pi * U / Prad)


if __name__ == '__main__':
    only = sys.argv[1:]
    out = {}
    # free-space reference with the same discretisation
    s0 = run(body=False)
    _, _, D0, P0 = gains(s0)
    out['free_Zin'] = [s0.Zin[0].real, s0.Zin[0].imag]
    out['free_Dmax_dBi'] = 10 * np.log10(D0.max())
    cases = {}
    for name, kw in {'s15_g30': dict(standoff=0.015, spacing=0.03),
                     's15_g20': dict(standoff=0.015, spacing=0.02),
                     's25_g30': dict(standoff=0.025, spacing=0.03),
                     's25_g20': dict(standoff=0.025, spacing=0.02),
                     's15_g30_wings': dict(standoff=0.015, spacing=0.03, wings=True),
                     's15_g30_wings45': dict(standoff=0.015, spacing=0.03, wings=True, drive_deg=45.0),
                     's15_g30_wings90': dict(standoff=0.015, spacing=0.03, wings=True, drive_deg=90.0)}.items():
        if only and name not in only:
            continue
        s = run(**kw)
        TH, PH, D, Prad = gains(s)
        GdB = 10 * np.log10(D)
        sph_w = np.sin(TH); sph_w /= sph_w.sum()
        c = dict(nseg=s.nseg, nbasis=s.nbasis, Zin=[s.Zin[0].real, s.Zin[0].imag],
                 Prad_over_Pin=Prad / s.Pin, Dmax_dBi=GdB.max(), Dmin_dBi=GdB.min(),
                 frac_above_m3=float(np.sum(sph_w * (GdB >= -3))),
                 frac_above_m10=float(np.sum(sph_w * (GdB >= -10))),
                 g_mx=dir_gain(s, [-1, 0, 0], Prad), g_px=dir_gain(s, [1, 0, 0], Prad),
                 g_pz=dir_gain(s, [0, 0, 1], Prad), g_mz=dir_gain(s, [0, 0, -1], Prad),
                 g_py=dir_gain(s, [0, 1, 0], Prad))
        cases[name] = c
        np.savez(Path(__file__).with_name(f'ch09_pattern_{name}.npz'), TH=TH, PH=PH, D=D)
        if name == 's15_g30':
            np.savez(Path(__file__).with_name('ch09_body_pattern.npz'), TH=TH, PH=PH, D=D)
            # free-space pattern on the same grid for the figure
            np.savez(Path(__file__).with_name('ch09_free_pattern.npz'), TH=TH, PH=PH, D=D0)
            # resonance on the body: sweep frequency at fixed length
            fs = np.linspace(400e6, 470e6, 15); xs = []
            for f in fs:
                xs.append(run(f=f, standoff=0.015, spacing=0.03).Zin[0])
            xs = np.array(xs)
            i = np.where(np.sign(xs.imag[:-1]) != np.sign(xs.imag[1:]))[0]
            if len(i):
                i = i[0]
                fr = fs[i] - xs.imag[i] * (fs[i + 1] - fs[i]) / (xs.imag[i + 1] - xs.imag[i])
                out['body_resonance_MHz'] = fr / 1e6
            out['body_sweep'] = {f'{f/1e6:.0f}': [z.real, z.imag] for f, z in zip(fs, xs)}
    out['cases'] = cases
    # free-space resonance with this discretisation for comparison
    fs = np.linspace(400e6, 470e6, 15); xs = np.array([run(f=f, body=False).Zin[0] for f in fs])
    i = np.where(np.sign(xs.imag[:-1]) != np.sign(xs.imag[1:]))[0][0]
    out['free_resonance_MHz'] = (fs[i] - xs.imag[i] * (fs[i + 1] - fs[i]) / (xs.imag[i + 1] - xs.imag[i])) / 1e6
    Path(__file__).with_name('ch09_body_dipole.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
