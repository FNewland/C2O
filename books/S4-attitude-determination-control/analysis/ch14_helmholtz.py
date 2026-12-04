"""WE14.1 - Helmholtz cage sizing for a 6U spacecraft (EOSAT-1).

Method: Biot-Savart for straight filament segments (closed form per segment),
square coil pairs (side a, spacing 0.5445 a, the square-coil Helmholtz spacing)
and circular pairs (radius R, spacing R) for comparison. Uniformity metric:
max |B - B0| / |B0| over the 6U box 0.100 x 0.226 x 0.366 m (geometry.yaml
bus.size_m) in each of its three axis-aligned orientations relative to the
coil axis; the sizing case is the worst orientation. Independent checks: the
on-axis closed form of a square loop and of a circular loop; the classical
circular Helmholtz centre field (4/5)^1.5 mu0 N I / R.
"""
import math, sys
import numpy as np
from scipy.optimize import brentq

MU0 = 4e-7*math.pi
BOX = np.array([0.100, 0.226, 0.366])
TOL = 0.01                       # +-1 % uniformity requirement (plan WE14.1)
B_RANGE = 60e-6                  # magnetometer range, manual 02_aocs.md 2.1.1
B_EARTH = 60e-6                  # [ASSUMPTION] local geomagnetic field to null, upper bound
N_TURNS = 50                     # [ASSUMPTION] turns per coil
OMEGA_TUMBLE = 2.0*math.pi/180   # B-dot test rate 2 deg/s (plan WE14.1)
B_ORBIT = 50e-6                  # [ASSUMPTION] representative |B| for rate emulation
N_ORBIT = 1.1037e-3              # rad/s, NUMBERS H1


def seg_field(P, A, B, I=1.0):
    """B at points P (n,3) from a straight segment A->B carrying I."""
    AB = B - A
    L = np.linalg.norm(AB); u = AB/L
    AP = P - A
    t = AP @ u
    perp = AP - np.outer(t, u)
    d = np.linalg.norm(perp, axis=1)
    d = np.where(d < 1e-12, 1e-12, d)
    c1 = t/np.sqrt(t**2 + d**2)
    c2 = (t - L)/np.sqrt((t - L)**2 + d**2)
    mag = MU0*I/(4*math.pi*d)*(c1 - c2)
    dirn = np.cross(u, perp/d[:, None])
    return mag[:, None]*dirn


def square_coil(P, a, z0, I=1.0):
    h = a/2
    c = [np.array([h, h, z0]), np.array([-h, h, z0]), np.array([-h, -h, z0]), np.array([h, -h, z0])]
    return sum(seg_field(P, c[i], c[(i+1) % 4], I) for i in range(4))


def circ_coil(P, R, z0, I=1.0, nseg=360):
    th = np.linspace(0, 2*math.pi, nseg+1)
    pts = [np.array([R*math.cos(t), R*math.sin(t), z0]) for t in th]
    return sum(seg_field(P, pts[i], pts[i+1], I) for i in range(nseg))


def pair_field(P, size, kind):
    if kind == "square":
        d = 0.5445*size
        return square_coil(P, size, d/2) + square_coil(P, size, -d/2)
    d = size
    return circ_coil(P, size, d/2) + circ_coil(P, size, -d/2)


def box_points(dims, n=7):
    g = [np.linspace(-x/2, x/2, n) for x in dims]
    X, Y, Z = np.meshgrid(*g, indexing="ij")
    return np.c_[X.ravel(), Y.ravel(), Z.ravel()]


def nonuniformity(size, kind, dims):
    P = box_points(dims)
    B = pair_field(P, size, kind)
    B0 = pair_field(np.zeros((1, 3)), size, kind)[0]
    return np.max(np.linalg.norm(B - B0, axis=1))/np.linalg.norm(B0)


def worst(size, kind):
    perms = [BOX[[0, 1, 2]], BOX[[2, 0, 1]], BOX[[1, 2, 0]]]   # coil axis = last
    return max(nonuniformity(size, kind, p) for p in perms)


def main():
    # independent checks of the field routines
    a = 1.0; z = 0.3
    Bsq = square_coil(np.array([[0, 0, z]]), a, 0.0)[0, 2]
    Bsq_cf = MU0*a**2/(2*math.pi*(z**2 + a**2/4)*math.sqrt(z**2 + a**2/2))
    R = 0.5
    Bc = circ_coil(np.array([[0, 0, z]]), R, 0.0)[0, 2]
    Bc_cf = MU0*R**2/(2*(R**2 + z**2)**1.5)
    Bh = pair_field(np.zeros((1, 3)), R, "circ")[0, 2]
    Bh_cf = (4/5)**1.5*MU0/R
    print(f"CHECK square loop on axis: BS {Bsq:.6e} vs closed form {Bsq_cf:.6e} T/A")
    print(f"CHECK circular loop on axis: BS {Bc:.6e} vs closed form {Bc_cf:.6e} T/A (360 segments)")
    print(f"CHECK circular Helmholtz centre: BS {Bh:.6e} vs (4/5)^1.5 mu0/R {Bh_cf:.6e} T/A")

    res = {}
    for kind in ("square", "circ"):
        f = lambda s: worst(s, kind) - TOL
        s_req = brentq(f, 0.4, 3.0, xtol=1e-3)
        res[kind] = s_req
        label = "side a" if kind == "square" else "radius R"
        print(f"{kind}: {label} for +-1 % over the 6U box (worst orientation) = {s_req:.3f} m")
        for o, p in zip(("long axis across", "long axis across (2)", "long axis on coil axis"),
                        [BOX[[0, 1, 2]], BOX[[2, 0, 1]], BOX[[1, 2, 0]]]):
            pass
    a = res["square"]
    print(f"wire per coil: circular perimeter {2*math.pi*res['circ']:.2f} m, square perimeter {4*a:.2f} m")
    # choose a buildable size: round up to next 0.05 m
    a_b = math.ceil(a/0.05)*0.05
    print(f"square side rounded up for build: {a_b:.2f} m, spacing {0.5445*a_b:.3f} m, "
          f"nonuniformity {100*worst(a_b,'square'):.2f} %")
    zz = np.linspace(0, 0.4, 4001)
    Pz = np.c_[np.zeros_like(zz), np.zeros_like(zz), zz]
    Bz = pair_field(Pz, a_b, "square"); B00 = pair_field(np.zeros((1, 3)), a_b, "square")[0]
    dz = np.linalg.norm(Bz - B00, axis=1)/np.linalg.norm(B00)
    z01 = zz[np.argmax(dz > 0.001)]; z1 = zz[np.argmax(dz > 0.01)]
    print(f"on-axis radius of the 0.1 % contour {z01:.3f} m, of the 1 % contour {z1:.3f} m, ratio {z01/z1:.2f} (fourth-order scaling 10^-0.25 = {10**-0.25:.2f})")
    B_per_At = pair_field(np.zeros((1, 3)), a_b, "square")[0, 2]   # T per ampere-turn
    B_need = B_RANGE + B_EARTH
    NI = B_need/B_per_At
    print(f"centre field per ampere-turn: {B_per_At*1e6:.3f} uT/(A turn)")
    print(f"field needed per axis (range + Earth null): {B_need*1e6:.0f} uT -> {NI:.1f} ampere-turns, "
          f"{NI/N_TURNS:.2f} A with {N_TURNS} turns")
    Bdot_tumble = OMEGA_TUMBLE*B_ORBIT
    Bdot_orbit = 2*N_ORBIT*B_ORBIT
    print(f"field rotation rate to emulate 2 deg/s tumble at 50 uT: {Bdot_tumble*1e6:.2f} uT/s")
    print(f"orbital field-direction rate 2n|B|: {Bdot_orbit*1e6:.3f} uT/s")
    # map for the figure
    return res, a_b


if __name__ == "__main__":
    main()
