"""Thin-wire method-of-moments solver used by S8 Chapters 9 and 11.

Formulation: pulse-current / pulse-charge scheme on a wire graph (the classical
thin-wire moment method, derived in
S8 Chapter 9 section 9.5.2).  Wires are straight segments joined at nodes; each
current basis runs from the centre of one segment, through a shared node, to the
centre of a second segment, so a node with d segments carries d-1 bases and
Kirchhoff's current law holds at every junction.  Charges are uniform over whole
segments.  The kernel is the reduced thin-wire kernel R = sqrt(d^2 + a^2); the
1/R part is integrated in closed form and the smooth remainder by Gauss-Legendre.

Inputs are SI (m, Hz).  Only numpy is needed.  This is a teaching solver: it is
checked in ch09_dipole.py against the induced-EMF closed form and by a power
balance (radiated power by far-field integration against input power).
"""
from __future__ import annotations
import numpy as np

C0 = 299_792_458.0
MU0 = 4e-7 * np.pi
EPS0 = 1.0 / (MU0 * C0**2)
ETA0 = MU0 * C0

_GX, _GW = np.polynomial.legendre.leggauss(8)


class WireModel:
    def __init__(self, tol=1e-6):
        self.nodes = []
        self._index = {}
        self.segs = []   # (n0, n1, radius)
        self.tol = tol

    def node(self, p):
        key = tuple(np.round(np.asarray(p, float) / self.tol).astype(np.int64))
        if key not in self._index:
            self._index[key] = len(self.nodes)
            self.nodes.append(np.asarray(p, float))
        return self._index[key]

    def add_wire(self, p0, p1, nseg, radius):
        """Straight wire from p0 to p1 cut into nseg segments; returns node ids."""
        p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
        ids = [self.node(p0 + (p1 - p0) * i / nseg) for i in range(nseg + 1)]
        for a, b in zip(ids[:-1], ids[1:]):
            self.segs.append((a, b, radius))
        return ids

    def add_plate(self, origin, u, v, nu, nv, radius):
        """Wire grid on the parallelogram origin + s*u + t*v, s,t in [0,1]."""
        origin = np.asarray(origin, float); u = np.asarray(u, float); v = np.asarray(v, float)
        for j in range(nv + 1):
            self.add_wire(origin + v * j / nv, origin + u + v * j / nv, nu, radius)
        for i in range(nu + 1):
            self.add_wire(origin + u * i / nu, origin + u * i / nu + v, nv, radius)

    def add_box(self, size, centre, spacing, radius, n=None):
        sx, sy, sz = size
        cx, cy, cz = centre
        x0, y0, z0 = cx - sx / 2, cy - sy / 2, cz - sz / 2
        if n is None:
            n = [max(1, int(round(s / spacing))) for s in size]
        ex, ey, ez = np.array([sx, 0, 0]), np.array([0, sy, 0]), np.array([0, 0, sz])
        o = np.array([x0, y0, z0])
        self.add_plate(o, ey, ez, n[1], n[2], radius)          # -X
        self.add_plate(o + ex, ey, ez, n[1], n[2], radius)     # +X
        self.add_plate(o, ex, ez, n[0], n[2], radius)          # -Y
        self.add_plate(o + ey, ex, ez, n[0], n[2], radius)     # +Y
        self.add_plate(o, ex, ey, n[0], n[1], radius)          # -Z
        self.add_plate(o + ez, ex, ey, n[0], n[1], radius)     # +Z

    def dedupe(self):
        seen = set(); out = []
        for a, b, r in self.segs:
            k = (min(a, b), max(a, b))
            if k not in seen and a != b:
                seen.add(k); out.append((a, b, r))
        self.segs = out


def _psi(obs, p0, p1, rad, k):
    """Average of exp(-jkR)/(4 pi R) over each source segment, at each obs point.
    obs (M,3); p0,p1 (N,3); rad (N,). Returns (M,N) complex."""
    d = p1 - p0
    L = np.linalg.norm(d, axis=1)
    t = d / L[:, None]
    rel = obs[:, None, :] - p0[None, :, :]                  # M,N,3
    z0 = np.einsum('mnk,nk->mn', rel, t)
    perp2 = np.einsum('mnk,mnk->mn', rel, rel) - z0**2
    rho = np.sqrt(np.maximum(perp2, 0.0) + rad[None, :]**2)
    static = np.arcsinh((L[None, :] - z0) / rho) - np.arcsinh(-z0 / rho)
    dyn = np.zeros_like(static, dtype=complex)
    for x, w in zip(_GX, _GW):
        l = 0.5 * L * (x + 1.0)
        R = np.sqrt(rho**2 + (l[None, :] - z0)**2)
        dyn += w * 0.5 * L[None, :] * (np.expm1(-1j * k * R) / R)
    return (static + dyn) / (4 * np.pi * L[None, :])


class Solution:
    pass


def solve(model: WireModel, freq, feeds, chunk=600):
    """feeds: list of (node_id, seg_from, seg_to, volts) or (node_id, volts) for a
    two-segment node.  Returns a Solution with currents, Zin and far-field tools."""
    model.dedupe()
    k = 2 * np.pi * freq / C0
    w = 2 * np.pi * freq
    P = np.array(model.nodes)
    S = np.array([[a, b] for a, b, _ in model.segs])
    rad = np.array([r for _, _, r in model.segs])
    p0, p1 = P[S[:, 0]], P[S[:, 1]]
    cen = 0.5 * (p0 + p1)
    nseg = len(S)
    # node -> incident segments
    inc = {}
    for s, (a, b) in enumerate(S):
        inc.setdefault(a, []).append(s); inc.setdefault(b, []).append(s)
    bases = []   # (node, seg_a, seg_b)
    for n, segs in inc.items():
        if len(segs) >= 2:
            for sb in segs[1:]:
                bases.append((n, segs[0], sb))
    nb = len(bases)
    # half segments: index 2*s + e, e=0 half touching S[s,0], e=1 half touching S[s,1]
    h0 = np.empty((2 * nseg, 3)); h1 = np.empty((2 * nseg, 3))
    h0[0::2] = p0; h1[0::2] = cen
    h0[1::2] = cen; h1[1::2] = p1
    hrad = np.repeat(rad, 2)
    hmid = 0.5 * (h0 + h1)
    # basis description: two halves with signed vectors along the path
    bh = np.empty((nb, 2), int); bvec = np.empty((nb, 2, 3)); ba = np.empty(nb, int); bb = np.empty(nb, int)
    for i, (n, sa, sb) in enumerate(bases):
        ea = 0 if S[sa, 0] == n else 1
        eb = 0 if S[sb, 0] == n else 1
        bh[i] = (2 * sa + ea, 2 * sb + eb)
        bvec[i, 0] = P[n] - cen[sa]          # from centre of sa to node
        bvec[i, 1] = cen[sb] - P[n]          # from node to centre of sb
        ba[i] = sa; bb[i] = sb
    # potential matrices
    Psi_s = np.empty((nseg, nseg), complex)
    for i0 in range(0, nseg, chunk):
        Psi_s[i0:i0 + chunk] = _psi(cen[i0:i0 + chunk], p0, p1, rad, k)
    used = np.unique(bh.ravel())
    pos = -np.ones(2 * nseg, int); pos[used] = np.arange(len(used))
    Psi_h = np.empty((len(used), len(used)), complex)
    for i0 in range(0, len(used), chunk):
        Psi_h[i0:i0 + chunk] = _psi(hmid[used[i0:i0 + chunk]], h0[used], h1[used], hrad[used], k)
    Z = np.zeros((nb, nb), complex)
    for hm in range(2):
        for hn in range(2):
            dot = np.einsum('mk,nk->mn', bvec[:, hm], bvec[:, hn])
            Z += 1j * w * MU0 * dot * Psi_h[np.ix_(pos[bh[:, hm]], pos[bh[:, hn]])]
    Z += (Psi_s[np.ix_(bb, bb)] - Psi_s[np.ix_(bb, ba)] - Psi_s[np.ix_(ba, bb)]
          + Psi_s[np.ix_(ba, ba)]) / (1j * w * EPS0)
    V = np.zeros(nb, complex)
    feed_idx = []
    for f in feeds:
        node, volts = f[0], f[-1]
        cand = [i for i, (n, sa, sb) in enumerate(bases) if n == node]
        if len(cand) != 1:
            raise ValueError('feed node must carry exactly one basis')
        V[cand[0]] += volts; feed_idx.append(cand[0])
    I = np.linalg.solve(Z, V)
    sol = Solution()
    sol.k, sol.freq, sol.I, sol.Z, sol.V = k, freq, I, Z, V
    sol.bvec, sol.bh, sol.hmid = bvec, bh, hmid
    sol.feed_idx = feed_idx
    sol.Zin = [V[i] / I[i] for i in feed_idx]
    sol.Pin = 0.5 * np.real(np.sum(V * np.conj(I)))
    sol.nbasis, sol.nseg = nb, nseg
    return sol


def far_field(sol, theta, phi):
    """Far-field E_theta, E_phi (V, times exp(-jkr)/r) for 1-D arrays theta, phi
    (same shape, radians)."""
    th = np.asarray(theta).ravel(); ph = np.asarray(phi).ravel()
    rhat = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], 1)
    thhat = np.stack([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)], 1)
    phhat = np.stack([-np.sin(ph), np.cos(ph), np.zeros_like(ph)], 1)
    w = 2 * np.pi * sol.freq
    A = np.zeros((len(th), 3), complex)
    for hh in range(2):
        mids = sol.hmid[sol.bh[:, hh]]                          # nb,3
        phase = np.exp(1j * sol.k * rhat @ mids.T)              # M,nb
        A += phase @ (sol.I[:, None] * sol.bvec[:, hh])         # M,3
    A *= MU0 / (4 * np.pi)
    Eth = -1j * w * np.einsum('mk,mk->m', A, thhat)
    Eph = -1j * w * np.einsum('mk,mk->m', A, phhat)
    return Eth.reshape(np.shape(theta)), Eph.reshape(np.shape(theta))


def pattern_grid(sol, nth=91, nph=180):
    th = np.linspace(0, np.pi, nth)
    ph = np.linspace(0, 2 * np.pi, nph, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    Eth, Eph = far_field(sol, TH, PH)
    U = (np.abs(Eth)**2 + np.abs(Eph)**2) / (2 * ETA0)       # W/sr
    dth = th[1] - th[0]; dph = ph[1] - ph[0]
    wts = np.sin(TH) * dth * dph
    wts[0, :] *= 0.5; wts[-1, :] *= 0.5
    Prad = np.sum(U * wts)
    D = 4 * np.pi * U / Prad
    return TH, PH, D, Prad, Eth, Eph
