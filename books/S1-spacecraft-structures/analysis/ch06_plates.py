#!/usr/bin/env python3
"""S1 Chapter 6 -- plates, panels and sandwich structures on EOSAT-1.

Writes analysis/out/ch06_plates.json.

  6A  Finite-difference plate eigen-solver (SSSS and CCCC, ghost-node clamped edge),
      grids 20/40/80 + Richardson; reproduces NUMBERS H4 for the stowed wing panel
  6B  Rayleigh-Ritz plate solver: Legendre-polynomial basis (free edges), point supports
      and edge supports imposed exactly through the null space of the constraint matrix,
      optional point masses.  Validated against the closed-form SSSS frequency and against
      the FD solver for an SSSS plate with a centre support.
  6C  WE 6.3 stowed wing panel: f1 against hold-down pattern (4 to 12 points)
  6D  WE 6.4 -Z deck under the imager: plain plate, ribbed plate, sandwich (Navier series
      with transverse shear for the sandwich); stiffness, frequency with the imager, rocking,
      stresses, sandwich failure modes, insert load
  6E  WE 6.1 OBC board on four standoffs: f1, Miles response, 3-sigma deflection and strain;
      effect of a centre standoff
  6F  Problem answers (CCCC plate, Rayleigh point mass, intracell buckling)
"""
from __future__ import annotations

import json
import math

import numpy as np
from numpy.polynomial import legendre as Lg
from scipy.linalg import eigh, null_space
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import eigsh

import ch05_common as C

R: dict = {}
TWO_PI = 2 * math.pi


def plate_D(E, h, nu):
    return E * h ** 3 / (12 * (1 - nu ** 2))


# ---------------------------------------------------------------------------- 6A FD
def fd_freq(a, b, D, rho_h, n, bc="SSSS", k=1, fixed_nodes=None):
    nx, ny = n, max(3, int(round(n * b / a)))
    hx, hy = a / (nx + 1), b / (ny + 1)

    def d2(m, h):
        return diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(m, m)) / h ** 2

    def d4(m, h, clamped):
        main = 6.0 * np.ones(m)
        if clamped:
            main[0] = main[-1] = 7.0                  # ghost w_-1 = w_1 (zero slope)
        else:
            main[0] = main[-1] = 5.0                  # ghost w_-1 = -w_1 (zero moment)
        return diags([np.ones(m - 2), -4 * np.ones(m - 1), main, -4 * np.ones(m - 1), np.ones(m - 2)],
                     [-2, -1, 0, 1, 2], shape=(m, m)) / h ** 4

    cl = bc == "CCCC"
    A = (kron(identity(ny), d4(nx, hx, cl)) + 2 * kron(d2(ny, hy), d2(nx, hx))
         + kron(d4(ny, hy, cl), identity(nx))).tocsr()
    if fixed_nodes:
        keep = np.ones(nx * ny, bool)
        for (fx, fy) in fixed_nodes:                # fractional positions -> nearest node
            i = int(round(fx * (nx + 1))) - 1
            j = int(round(fy * (ny + 1))) - 1
            keep[j * nx + i] = False
        A = A[keep][:, keep]
    lam = np.sort(eigsh(A.tocsc(), k=k, sigma=0, which="LM", return_eigenvectors=False))
    return np.sqrt(D / rho_h * lam) / TWO_PI


def fd_study(a, b, D, rho_h, bc="SSSS", fixed_nodes=None, grids=(20, 40, 80)):
    f = [float(fd_freq(a, b, D, rho_h, n, bc, 1, fixed_nodes)[0]) for n in grids]
    return dict(grids=list(grids), f=f, richardson=(4 * f[2] - f[1]) / 3)


wing_a, wing_b = C.PANEL                     # 0.209 x 0.342 m
m_panel = C.M_WING / 2
h_w = 1.6e-3
E_fr, nu_fr = C.MAT["FR-4"]["E"], C.MAT["FR-4"]["nu"]
D_w = plate_D(E_fr, h_w, nu_fr)
rh_w = m_panel / (wing_a * wing_b)
f_ssss = math.pi / 2 * (1 / wing_a ** 2 + 1 / wing_b ** 2) * math.sqrt(D_w / rh_w)
R["wing"] = dict(a=wing_a, b=wing_b, m_panel=m_panel, h=h_w, D=D_w, rho_h=rh_w, f_ssss_closed=f_ssss,
                 fd=fd_study(wing_a, wing_b, D_w, rh_w), margin_40Hz=f_ssss / 40 - 1)


# ---------------------------------------------------------------------------- 6B Ritz
class RitzPlate:
    """Rectangular plate on [0,a]x[0,b]; w = sum c_ij P_i(xi) P_j(eta), xi = 2x/a - 1."""

    def __init__(self, a, b, D, nu, rho_h, N=14, nq=40):
        self.a, self.b, self.D, self.nu, self.rho_h, self.N = a, b, D, nu, rho_h, N
        xq, wq = Lg.leggauss(nq)
        P = np.zeros((N + 1, nq)); P1 = np.zeros_like(P); P2 = np.zeros_like(P)
        for i in range(N + 1):
            c = np.zeros(N + 1); c[i] = 1
            P[i] = Lg.legval(xq, c)
            P1[i] = Lg.legval(xq, Lg.legder(c, 1))
            P2[i] = Lg.legval(xq, Lg.legder(c, 2))
        sx, sy = 2 / a, 2 / b                       # d/dx = sx d/dxi
        jac = (a / 2) * (b / 2)

        def I(A_, B_):
            return (A_ * wq) @ B_.T                 # integral over xi of A_i * B_k

        I00, I11, I22, I02, I20 = I(P, P), I(P1, P1), I(P2, P2), I(P, P2), I(P2, P)
        # stiffness: D [w_xx^2 + w_yy^2 + 2 nu w_xx w_yy + 2 (1-nu) w_xy^2]
        Kxx = np.kron(I22, I00) * sx ** 4
        Kyy = np.kron(I00, I22) * sy ** 4
        Kxy = (np.kron(I20, I02) + np.kron(I02, I20)) * sx ** 2 * sy ** 2 * nu
        Kt = np.kron(I11, I11) * sx ** 2 * sy ** 2 * 2 * (1 - nu)
        self.K = D * jac * (Kxx + Kyy + Kxy + Kt)
        self.M = rho_h * jac * np.kron(I00, I00)
        self.nb = (N + 1) ** 2

    def phi(self, x, y, dx=0, dy=0):
        """Basis row vector at (x, y) (or its derivatives)."""
        xi, eta = 2 * x / self.a - 1, 2 * y / self.b - 1
        px = np.array([Lg.legval(xi, Lg.legder(np.eye(self.N + 1)[i], dx)) for i in range(self.N + 1)])
        py = np.array([Lg.legval(eta, Lg.legder(np.eye(self.N + 1)[j], dy)) for j in range(self.N + 1)])
        return np.kron(px * (2 / self.a) ** dx, py * (2 / self.b) ** dy)

    def solve(self, points=(), edges=(), masses=(), k=6, n_edge=60):
        Crows = [self.phi(x, y) for (x, y) in points]
        for e in edges:                              # 'x0','xa','y0','yb'
            s = np.linspace(0, 1, n_edge)
            for t in s:
                if e == "x0": Crows.append(self.phi(0.0, t * self.b))
                if e == "xa": Crows.append(self.phi(self.a, t * self.b))
                if e == "y0": Crows.append(self.phi(t * self.a, 0.0))
                if e == "yb": Crows.append(self.phi(t * self.a, self.b))
        Z = null_space(np.array(Crows), rcond=1e-10) if Crows else np.eye(self.nb)
        M = self.M.copy()
        for (mm, x, y) in masses:
            ph = self.phi(x, y); M += mm * np.outer(ph, ph)
        Kr, Mr = Z.T @ self.K @ Z, Z.T @ M @ Z
        lam, v = eigh(Kr, Mr)
        f = np.sqrt(np.clip(lam, 0, None)) / TWO_PI
        self.Z, self.vec, self.Mfull = Z, Z @ v, M
        return f[:k]

    def w(self, coef, x, y, dx=0, dy=0):
        return float(self.phi(x, y, dx, dy) @ coef)


rp = RitzPlate(wing_a, wing_b, D_w, nu_fr, rh_w, N=14)
val = {}
val["ssss_ritz"] = float(rp.solve(edges=("x0", "xa", "y0", "yb"))[0])
val["ssss_closed"] = f_ssss
val["free_free_first6"] = [float(v) for v in rp.solve(k=6)]
val["ssss_centre_ritz"] = float(rp.solve(points=[(wing_a / 2, wing_b / 2)], edges=("x0", "xa", "y0", "yb"))[0])
val["ssss_centre_fd"] = fd_study(wing_a, wing_b, D_w, rh_w, "SSSS", fixed_nodes=[(0.5, 0.5)], grids=(21, 41, 81))
# basis convergence for one point-support case
conv = {}
for N in (8, 10, 12, 14, 16):
    rpn = RitzPlate(wing_a, wing_b, D_w, nu_fr, rh_w, N=N)
    e = 0.010
    pts = [(x, y) for x in (e, wing_a - e) for y in (e, wing_b / 2, wing_b - e)]
    conv[N] = float(rpn.solve(points=pts)[0])
val["convergence_6pt"] = conv
R["ritz_validation"] = val


# ---------------------------------------------------------------------------- 6C WE 6.3
def grid_points(a, b, nx, ny, e, centre=False):
    pts = [(x, y) for x in np.linspace(e, a - e, nx) for y in np.linspace(e, b - e, ny)]
    if centre:
        pts.append((a / 2, b / 2))
    return pts


e_in = 0.010   # hold-down inset from the panel edge [ASSUMPTION]
configs = {
    "4_corners": grid_points(wing_a, wing_b, 2, 2, e_in),
    "5_corners_centre": grid_points(wing_a, wing_b, 2, 2, e_in, True),
    "6_2x3": grid_points(wing_a, wing_b, 2, 3, e_in),
    "7_2x3_centre": grid_points(wing_a, wing_b, 2, 3, e_in, True),
    "8_2x4": grid_points(wing_a, wing_b, 2, 4, e_in),
    "9_3x3": grid_points(wing_a, wing_b, 3, 3, e_in),
    "12_3x4": grid_points(wing_a, wing_b, 3, 4, e_in),
}
hd = {}
for name, pts in configs.items():
    f = rp.solve(points=pts, k=3)
    hd[name] = dict(n=len(pts), f1=float(f[0]), f2=float(f[1]), f3=float(f[2]))
# hinge-line idealisation: one long edge simply supported (hinge side) + points on the far side
f_edge = rp.solve(points=[(wing_a - e_in, y) for y in np.linspace(e_in, wing_b - e_in, 2)], edges=("x0",), k=2)
hd["edge+2"] = dict(n="hinge edge + 2", f1=float(f_edge[0]), f2=float(f_edge[1]))
f_edge3 = rp.solve(points=[(wing_a - e_in, y) for y in np.linspace(e_in, wing_b - e_in, 3)], edges=("x0",), k=2)
hd["edge+3"] = dict(n="hinge edge + 3", f1=float(f_edge3[0]), f2=float(f_edge3[1]))
f_edge3c = rp.solve(points=[(wing_a - e_in, y) for y in np.linspace(e_in, wing_b - e_in, 3)]
                    + [(wing_a / 2, wing_b / 2)], edges=("x0",), k=2)
hd["edge+3+centre"] = dict(n="hinge edge + 3 + centre", f1=float(f_edge3c[0]), f2=float(f_edge3c[1]))
first_ok = [k for k, v in hd.items() if isinstance(v["n"], int) and v["f1"] >= 100.0]
R["WE6.2"] = dict(inset=e_in, configs=hd, first_meeting_100Hz=first_ok[0] if first_ok else None)
# flexural rigidity needed for 100 Hz (areal density held at 7.48 kg/m^2: f scales with sqrt(D))
R["WE6.2"]["D_required_100Hz"] = {k: D_w * (100.0 / hd[k]["f1"]) ** 2 for k in ("4_corners", "6_2x3", "9_3x3")}
R["WE6.2"]["fr4_h_required_4pt_mm"] = 1e3 * h_w * (100.0 / hd["4_corners"]["f1"]) ** (2 / 3)
# aluminium-face honeycomb substrate: 0.3 mm 6061 faces on 5 mm core
_tf, _tc = 0.3e-3, 5.0e-3
_Dsw = C.MAT["Al6061-T6"]["E"] * _tf * (_tc + _tf) ** 2 / (2 * (1 - 0.33 ** 2))
R["WE6.2"]["sandwich_0.3_5_D"] = _Dsw
R["WE6.2"]["areal_fr4_1.6"] = C.MAT["FR-4"]["rho"] * h_w
R["WE6.2"]["areal_sandwich_0.3_5"] = 2 * C.MAT["Al6061-T6"]["rho"] * _tf + C.MAT["HC-5052-3.2-50"]["rho"] * _tc + 2 * 0.15
R["WE6.2"]["sandwich_0.3_5_f"] = {k: hd[k]["f1"] * math.sqrt(_Dsw / D_w) for k in ("4_corners", "6_2x3", "9_3x3")}
# mode shape of the 4-corner and the baseline case for the figure
R["WE6.2"]["baseline_choice"] = "9_3x3"

# ---------------------------------------------------------------------------- 6D WE 6.4
m6 = C.MAT["Al6061-T6"]
hc = C.MAT["HC-5052-3.2-50"]
deck_a, deck_b = 0.210, 0.092         # clear span, Y x X, simply supported edges [ASSUMPTION]
s_b = 0.035                           # bolt offsets from the centre (70 mm square) [ASSUMPTION, E-13 pattern]
patch = 0.008                         # bracket foot patch, square [ASSUMPTION]
bolts = [(deck_a / 2 + sx * s_b, deck_b / 2 + sy * s_b) for sx in (-1, 1) for sy in (-1, 1)]
H5_3sigma_g = 3 * C.miles(300.0, 10.0, float(C.envelope([300.0])[0]))
F3s = C.M_IMAGER * H5_3sigma_g * C.G0            # NUMBERS H5.4 (444 N)


def navier(designs, loads, a, b, nterm=151):
    """SS orthotropic plate with optional transverse shear (S); patch loads [(P, x, y, u, v)].

    Returns functions for w, Mx, My, Qx, Qy at a point (bending part for moments).
    designs: dict(D11, D22, H, nu, S or None)
    """
    D11, D22, H, nu, S = designs["D11"], designs["D22"], designs["H"], designs["nu"], designs.get("S")
    m = np.arange(1, nterm + 1)[:, None]
    n = np.arange(1, nterm + 1)[None, :]
    al, be = m * math.pi / a, n * math.pi / b
    q = np.zeros((nterm, nterm))
    for (P, x0, y0, u, v) in loads:
        q0 = P / (u * v)
        q += (16 * q0 / (math.pi ** 2 * m * n)) * np.sin(al * x0) * np.sin(be * y0) \
            * np.sin(al * u / 2) * np.sin(be * v / 2)
    Dmn = D11 * al ** 4 + 2 * H * al ** 2 * be ** 2 + D22 * be ** 4
    wb = q / Dmn
    ws = q / (S * (al ** 2 + be ** 2)) if S else np.zeros_like(q)

    def field(x, y):
        sx, sy, cx, cy = np.sin(al * x), np.sin(be * y), np.cos(al * x), np.cos(be * y)
        w = float(np.sum((wb + ws) * sx * sy))
        wxx = float(np.sum(-wb * al ** 2 * sx * sy))
        wyy = float(np.sum(-wb * be ** 2 * sx * sy))
        Mx = -(D11 * wxx + nu * math.sqrt(D11 * D22) * wyy)
        My = -(D22 * wyy + nu * math.sqrt(D11 * D22) * wxx)
        Qx = float(np.sum(wb * (D11 * al ** 3 + H * al * be ** 2) * cx * sy))
        Qy = float(np.sum(wb * (D22 * be ** 3 + H * al ** 2 * be) * sx * cy))
        return dict(w=w, Mx=Mx, My=My, Qx=Qx, Qy=Qy)

    def ke_integral():
        # integral of w^2 over the plate = (a b / 4) sum (w_mn)^2
        return a * b / 4 * float(np.sum((wb + ws) ** 2))
    return field, ke_integral


def deck_designs():
    E, nu, rho = m6["E"], m6["nu"], m6["rho"]
    out = {}
    t = 3.0e-3
    Dp = plate_D(E, t, nu)
    out["plain_3mm"] = dict(D11=Dp, D22=Dp, H=Dp, nu=nu, S=None, areal=rho * t, t=t, kind="plate")
    # ribbed: skin 1.5 mm, ribs 1.5 mm wide x 6.5 mm above the skin, 30 mm pitch both ways
    ts, br, hr, p = 1.5e-3, 1.5e-3, 6.5e-3, 0.030
    A1, A2 = p * ts, br * hr
    z1, z2 = ts / 2, ts + hr / 2
    zc = (A1 * z1 + A2 * z2) / (A1 + A2)
    Ipitch = p * ts ** 3 / 12 + A1 * (z1 - zc) ** 2 + br * hr ** 3 / 12 + A2 * (z2 - zc) ** 2
    Dr = E * Ipitch / p
    Ds = plate_D(E, ts, nu)
    out["ribbed_1.5+6.5"] = dict(D11=Dr, D22=Dr, H=Ds, nu=0.0, S=None,
                                 areal=rho * (ts + 2 * br * hr / p), zc=zc, ctop=ts + hr - zc,
                                 cbot=zc, Ipitch=Ipitch, kind="ribbed")
    hr2 = 10.5e-3
    A2b, z2b = br * hr2, ts + hr2 / 2
    zc2 = (A1 * z1 + A2b * z2b) / (A1 + A2b)
    Ip2 = p * ts ** 3 / 12 + A1 * (z1 - zc2) ** 2 + br * hr2 ** 3 / 12 + A2b * (z2b - zc2) ** 2
    out["ribbed_1.5+10.5"] = dict(D11=E * Ip2 / p, D22=E * Ip2 / p, H=Ds, nu=0.0, S=None,
                                  areal=rho * (ts + 2 * br * hr2 / p), zc=zc2, ctop=ts + hr2 - zc2,
                                  cbot=zc2, Ipitch=Ip2, kind="ribbed")
    # sandwich: 0.5 mm 6061 faces, 8 mm 5052 honeycomb, film adhesive 0.15 kg/m^2 per face [ASSUMPTION]
    tf, tcore = 0.5e-3, 8.0e-3
    d = tcore + tf
    Dsw = E * tf * d ** 2 / (2 * (1 - nu ** 2))
    S = hc["Gc"] * d ** 2 / tcore
    out["sandwich_0.5/8/0.5"] = dict(D11=Dsw, D22=Dsw, H=Dsw, nu=nu, S=S,
                                     areal=2 * rho * tf + hc["rho"] * tcore + 2 * 0.15,
                                     tf=tf, tc=tcore, d=d, kind="sandwich")
    return out


deck = {}
area = deck_a * deck_b
for name, des in deck_designs().items():
    P_unit = 1.0
    loads = [(P_unit, x, y, patch, patch) for (x, y) in bolts]
    field, ke = navier(des, loads, deck_a, deck_b)
    w_b = field(*bolts[0])["w"]
    k_trans = 4 * P_unit / w_b                       # translation stiffness of the 4-point pattern
    m_plate = des["areal"] * area
    # Rayleigh with the static shape: KE = 1/2 w^2 (m_img + rho_h * int(phi^2)) where phi = w / w_b
    m_plate_eff = des["areal"] * ke() / w_b ** 2
    f_deck = math.sqrt(k_trans / (C.M_IMAGER + m_plate_eff)) / TWO_PI
    # rocking: moment about the X axis (bolt pairs at y +- s_b) and about the Y axis (x +- s_b)
    rock = {}
    for axis, sel in (("about_X", lambda x, y: 1 if y > deck_b / 2 else -1),
                      ("about_Y", lambda x, y: 1 if x > deck_a / 2 else -1)):
        Mo = 1.0
        Fp = Mo / (2 * 2 * s_b)                     # 4 bolts, lever 2 s_b between pairs
        loads_r = [(sel(x, y) * Fp, x, y, patch, patch) for (x, y) in bolts]
        fr, _ = navier(des, loads_r, deck_a, deck_b)
        wp = [fr(x, y)["w"] for (x, y) in bolts]
        theta = (max(wp) - min(wp)) / (2 * s_b)
        k_th = Mo / theta
        h_cg = 0.176 / 2
        I_cg = C.M_IMAGER * (0.176 ** 2 + 0.0983 ** 2) / 12
        f_r = math.sqrt(k_th / (C.M_IMAGER * h_cg ** 2 + I_cg)) / TWO_PI
        rock[axis] = dict(k_theta=k_th, f_rock=f_r)
    # strength: design ultimate per bolt patch under the 3-sigma axial load
    P_u = C.J_U * F3s / 4
    P_y = C.J_Y * F3s / 4
    fu, _ = navier(des, [(P_u, x, y, patch, patch) for (x, y) in bolts], deck_a, deck_b)
    st = fu(*bolts[0])
    Mmax = max(abs(st["Mx"]), abs(st["My"]))
    Qmax = max(abs(st["Qx"]), abs(st["Qy"]))
    # also check plate centre (moments from four loads superpose there)
    stc = fu(deck_a / 2, deck_b / 2)
    Mmax = max(Mmax, abs(stc["Mx"]), abs(stc["My"]))
    rec = dict(D11=des["D11"], D22=des["D22"], areal=des["areal"], m_plate=m_plate, w_bolt_per_N=w_b / 4,
               k_trans=k_trans, m_plate_eff=m_plate_eff, f_deck=f_deck, rocking=rock,
               P_u_per_bolt=P_u, M_u=Mmax, Q_u=Qmax)
    if des["kind"] == "plate":
        sig = 6 * Mmax / des["t"] ** 2
        rec.update(sigma_u=sig, MoS_u=m6["su"] / sig - 1, MoS_y=m6["sy"] / (sig * C.J_Y / C.J_U) - 1)
    elif des["kind"] == "ribbed":
        sig = Mmax * 0.030 * des["ctop"] / des["Ipitch"]   # moment per width x pitch / section modulus
        rec.update(sigma_u=sig, MoS_u=m6["su"] / sig - 1, MoS_y=m6["sy"] / (sig * C.J_Y / C.J_U) - 1)
    else:
        tf, d = des["tf"], des["d"]
        sig_f = Mmax / (tf * d)
        tau_c = Qmax / d
        s_wr = 0.5 * (m6["E"] * hc["Ec"] * hc["Gc"]) ** (1 / 3)
        s_ic = 2 * m6["E"] / (1 - m6["nu"] ** 2) * (tf / hc["cell"]) ** 2
        P_ins_u = C.J_U * C.KLD * F3s / 4
        rec.update(sigma_face_u=sig_f, MoS_face_u=m6["su"] / sig_f - 1,
                   tau_core_u=tau_c, MoS_core=hc["tau_allow"] / tau_c - 1,
                   sigma_wrinkle=s_wr, MoS_wrinkle=s_wr / sig_f - 1,
                   sigma_intracell=s_ic, MoS_intracell=s_ic / sig_f - 1,
                   P_insert_u=P_ins_u, insert_allow=1000.0, MoS_insert=1000.0 / P_ins_u - 1)
    # series with a bracket: bracket-alone frequency needed so that 1/f^2 = 1/f_deck^2 + 1/f_br^2 gives 300 Hz
    f_low = min(f_deck, min(v["f_rock"] for v in rock.values()))
    rec["f_lowest_deck"] = f_low
    rec["f_bracket_needed_for_300"] = (1 / math.sqrt(1 / 300 ** 2 - 1 / f_low ** 2)) if f_low > 300 else None
    deck[name] = rec
R["WE6.3"] = dict(span=[deck_a, deck_b], bolt_offset=s_b, patch=patch, F3sigma=F3s,
                  H5_3sigma_g=H5_3sigma_g, designs=deck)

# ---------------------------------------------------------------------------- 6E WE 6.1
pcb_a, pcb_b, pcb_h, pcb_m = 0.09017, 0.09589, 1.6e-3, 0.100   # PC/104 outline; mass [ASSUMPTION]
# Mounting holes of a bought PC/104 board, origin at the corner away from the stack connector, x along the 90.17 mm
# edge: two open KiCad boards (SatNOGS COMMS v0.3, AcubeSAT OBC) agree within 0.02 mm; LibreCube rounds them to
# (5, 5), (85, 5), (9, 91), (82.5, 91) [SOURCES: LIBRECUBE-BOARD, PC104-SPEC]. The pattern is asymmetric and there is
# no centre hole; the centre support below exists only on a board the project lays out itself.
pcb_holes = [(0.00508, 0.00508), (0.08509, 0.00508), (0.00889, 0.090805), (0.08255, 0.090805)]
pcb_centre = (pcb_a / 2, pcb_b / 2)
D_p = plate_D(E_fr, pcb_h, nu_fr)
rh_p = pcb_m / (pcb_a * pcb_b)
rpp = RitzPlate(pcb_a, pcb_b, D_p, nu_fr, rh_p, N=14)
pcb = {}
xq, wq = Lg.leggauss(30)
Xg = (xq + 1) * pcb_a / 2; Yg = (xq + 1) * pcb_b / 2
Wg = np.outer(wq, wq) * (pcb_a / 2) * (pcb_b / 2)
for tag, pts in (("4_standoffs", list(pcb_holes)),
                 ("4_plus_centre", list(pcb_holes) + [pcb_centre])):
    f = rpp.solve(points=pts, k=6)
    best = None
    meffs = []
    for i in range(6):
        vec = rpp.vec[:, i]
        vals = np.array([[rpp.w(vec, x, y) for y in Yg] for x in Xg])
        num = rh_p * np.sum(Wg * vals); den = rh_p * np.sum(Wg * vals ** 2)
        meff = num ** 2 / den
        meffs.append(float(meff / pcb_m))
        if best is None or meff > best[1]:
            best = (i, meff, vec, vals, num, den)
    i, meff, vec, vals, num, den = best
    jmax = np.unravel_index(np.argmax(np.abs(vals)), vals.shape)
    xc, yc = float(Xg[jmax[0]]), float(Yg[jmax[1]])
    phc = rpp.w(vec, xc, yc)
    ph = vec / phc
    Gam = num / den * phc            # participation with phi normalised to 1 at the response point
    fn = float(f[i])
    asd = float(C.envelope([fn])[0])
    g_rms_base_mode = C.miles(fn, 10.0, asd)
    g3_resp = 3 * Gam * g_rms_base_mode
    z3 = g3_resp * C.G0 / (TWO_PI * fn) ** 2
    curv = max(abs(rpp.w(ph, xc, yc, 2, 0)), abs(rpp.w(ph, xc, yc, 0, 2)))
    strain3 = z3 * curv * pcb_h / 2
    pcb[tag] = dict(f1=float(f[0]), f_dominant=fn, mode_index=i, f_list=[float(v) for v in f],
                    Gamma=Gam, meff_fraction=meff / pcb_m, meff_fractions=meffs, asd_at_f=asd,
                    miles_grms=g_rms_base_mode, accel_3sigma_g=g3_resp, defl_3sigma=z3,
                    curvature_per_unit_defl=curv, strain_3sigma=strain3, response_point=[xc, yc])
R["WE6.4"] = dict(a=pcb_a, b=pcb_b, h=pcb_h, m=pcb_m, holes=pcb_holes, D=D_p, rho_h=rh_p, cases=pcb,
                  stack_pitch=0.01524)

# ---------------------------------------------------------------------------- 6F problems
# P6.1: CCCC and SSSS 200 x 300 x 2 mm aluminium (6061)
pa, pb, ph_ = 0.200, 0.300, 2.0e-3
Dp1 = plate_D(m6["E"], ph_, m6["nu"]); rh1 = m6["rho"] * ph_
R["P6.1"] = dict(D=Dp1, rho_h=rh1,
                 ssss_closed=math.pi / 2 * (1 / pa ** 2 + 1 / pb ** 2) * math.sqrt(Dp1 / rh1),
                 cccc_fd=fd_study(pa, pb, Dp1, rh1, "CCCC"))
R["P6.1"]["ratio"] = R["P6.1"]["cccc_fd"]["richardson"] / R["P6.1"]["ssss_closed"]
# P6.2: wing panel SSSS with 0.2 kg at the centre
m_add = 0.2
M_eff = rh_w * wing_a * wing_b / 4
f_ray = f_ssss * math.sqrt(M_eff / (M_eff + m_add))
f_ritz_m = float(rp.solve(edges=("x0", "xa", "y0", "yb"), masses=[(m_add, wing_a / 2, wing_b / 2)])[0])
R["P6.2"] = dict(M_eff=M_eff, f_rayleigh=f_ray, f_ritz=f_ritz_m)
# P6.3: face sheet for a limit moment of 50 N m/m at an insert, d = 8.5 mm, 6061 faces, factor 1.875 x KLD 1.2
M_lim, d_s = 50.0, 8.5e-3
R["P6.3"] = dict(M_limit=M_lim, d=d_s, factor=C.J_U * C.KLD,
                 tf_required=C.J_U * C.KLD * M_lim / (d_s * m6["su"]))
# P6.7: intracell buckling, 0.3 mm 6061 face, 6.4 mm cell
R["P6.7"] = dict(sigma_ic=2 * m6["E"] / (1 - m6["nu"] ** 2) * (0.3e-3 / 6.4e-3) ** 2,
                 sigma_ic_9p5=2 * m6["E"] / (1 - m6["nu"] ** 2) * (0.3e-3 / 9.5e-3) ** 2)
R["WE6.3"]["ratio_translation_over_rocking"] = {k: v["f_deck"] / v["f_lowest_deck"] for k, v in deck.items()}

if __name__ == "__main__":
    C.OUT.mkdir(exist_ok=True)
    with open(C.OUT / "ch06_plates.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    print(json.dumps(R, indent=1, default=float))
