#!/usr/bin/env python3
"""Reviewer's independent recomputations (different route from the authors' scripts).
Only the CIRA-72 table and constants are taken as data from 00_baseline_check.py."""
import math, sys, importlib.util, numpy as np
from scipy import integrate, special
spec = importlib.util.spec_from_file_location("b", "/home/claude/fnewland/c2o/books/L2-space-sustainability/analysis/00_baseline_check.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
MU, RE, YR = 398600.4418e9, 6378.137e3, 365.25*86400; g0 = 9.80665
H0, R0, HS = b._H0, b._R0, b._HS
out = {}
def rho(h, k=1.0):
    i = max(0, np.searchsorted(H0, h, side="right")-1); return k*R0[i]*math.exp(-(h-H0[i])/HS[i])
# R1: circular lifetime by adaptive quadrature layer by layer (scipy.quad, exact layer breakpoints)
def life_circ(h0, B, k):
    pts = [120e3] + [x for x in H0 if 120e3 < x < h0] + [h0]
    t = sum(integrate.quad(lambda h: B/(rho(h,k)*math.sqrt(MU*(RE+h))), pts[j], pts[j+1], epsrel=1e-10)[0] for j in range(len(pts)-1))
    return t/YR
out["R1 H1a natural mean (4.95)"] = life_circ(513e3, 77.9, 1)
out["R1 H1b natural solmin (14.15)"] = life_circ(513e3, 77.9, 0.35)
# R2: disposal dv by numerical two-body propagation of the post-burn state (RK45), find perigee
r1 = RE+513e3; vc = math.sqrt(MU/r1); rp = RE+390e3
dv_cf = vc - math.sqrt(MU*(2/r1 - 2/(r1+rp)))
def perigee_after(dv):
    def f(t, y): r = np.linalg.norm(y[:2]); return [y[2], y[3], -MU*y[0]/r**3, -MU*y[1]/r**3]
    T = 2*math.pi*math.sqrt(r1**3/MU)
    s = integrate.solve_ivp(f, (0, T), [r1, 0, 0, vc-dv], rtol=1e-11, atol=1e-6, dense_output=True)
    tt = np.linspace(0, T, 20001); return (np.min(np.linalg.norm(s.sol(tt)[:2], axis=0))-RE)/1e3
from scipy.optimize import brentq
dv_num = brentq(lambda d: perigee_after(d)-390.0, 30, 40, xtol=1e-4)
out["R2 disposal dv numeric propagation (34.32)"] = dv_num
# R3: eccentric residual lifetime: RK4 fixed step on (ra, rp) with averaging by Gauss-Legendre in true anomaly
xg, wg = np.polynomial.legendre.leggauss(400); f_ = math.pi*(xg+1); wf = math.pi*wg
def rates(a, e, B, k):
    p = a*(1-e*e); r = p/(1+e*np.cos(f_)); v2 = MU*(2/r-1/a); v = np.sqrt(v2)
    rh = np.array([rho(x-RE, k) for x in r]); aT = -rh*v2/(2*B)
    dtdf = r*r/math.sqrt(MU*p)          # time weighting
    da = 2*a*a*v*aT/MU; de = 2*(e+np.cos(f_))*aT/v
    T = np.sum(wf*dtdf)
    return np.sum(wf*da*dtdf)/T, np.sum(wf*de*dtdf)/T
def life_ecc(ha, hp, B, k, dt=86400.0):
    ra, rp_ = RE+ha, RE+hp; a, e, t = (ra+rp_)/2, (ra-rp_)/(ra+rp_), 0.0
    while a*(1-e) > RE+120e3:
        def F(y): da, de = rates(y[0], max(y[1], 0), B, k); return np.array([da, de if y[1] > 1e-7 else min(de, 0)])
        y = np.array([a, e]); k1 = F(y); k2 = F(y+dt/2*k1); k3 = F(y+dt/2*k2); k4 = F(y+dt*k3)
        y = y+dt/6*(k1+2*k2+2*k3+k4); a, e = y[0], max(y[1], 0); t += dt
        if a*(1-e)-RE < 200e3: dt = 3600.0
    return t/YR
out["R3 H3a residual mean (1.46)"] = life_ecc(513e3, 390e3, 77.9, 1)
out["R3 H3b residual solmin (4.17)"] = life_ecc(513e3, 390e3, 77.9, 0.35, dt=2*86400)
# R4: tumbling cross-section by Cauchy closed form
bx, by, bz = 0.100, 0.226, 0.366
out["R4 S1a tumbling area Cauchy (0.214)"] = 2*(bx*by+bx*bz+by*bz)/4 + 4*0.209*0.342/2
# R5: Pc WE 9.1 by 2-D numerical integration over the hard-body disc
mx, mz, sx, sz = 40.0, 150.0, 50.0, 300.0
def pc(R):
    g = lambda z, x: math.exp(-0.5*((x-mx)/sx)**2-0.5*((z-mz)/sz)**2)/(2*math.pi*sx*sz)
    return integrate.dblquad(g, -R, R, lambda x: -math.sqrt(R*R-x*x), lambda x: math.sqrt(R*R-x*x), epsabs=1e-14)[0]
out["R5 Pc HBR0.5 (5.34e-6)"] = pc(0.5); out["R5 Pc HBR1.0 (2.14e-5)"] = pc(1.0)
# R6: CAM along-track: two-body propagation of a 29.3 mm/s prograde burn, separation after one orbit
T = 2*math.pi*math.sqrt(r1**3/MU)
def sep(dv, t):
    def f(tt, y): r = np.linalg.norm(y[:2]); return [y[2], y[3], -MU*y[0]/r**3, -MU*y[1]/r**3]
    a_ = integrate.solve_ivp(f, (0, t), [r1, 0, 0, vc], rtol=1e-12, atol=1e-7).y[:, -1]
    b_ = integrate.solve_ivp(f, (0, t), [r1, 0, 0, vc+dv], rtol=1e-12, atol=1e-7).y[:, -1]
    return np.linalg.norm(a_[:2]-b_[:2])
out["R6 dv for 500 m after 1 orbit, numerical (29.3 mm/s)"] = 1e3*brentq(lambda d: sep(d, T)-500, 0.01, 0.05)
# R7: depletion burn: rocket equation and perigee from energy
m0 = 12.0+0.044; m1 = 12.0+0.005
dvd = 196*g0*math.log(m0/m1)
ra = RE+513e3; v_a = math.sqrt(MU*(2/ra-2/(ra+rp)))
v2 = v_a-dvd; a2 = 1/(2/ra-v2**2/MU); out["R7 depletion dv (6.23)"] = dvd
out["R7 perigee after depletion (368.0)"] = (2*a2-ra-RE)/1e3
# R8: flywheel radius from inertia, Ti tank terminal KE
out["R8 flywheel r mm (32.2)"] = 1e3*math.sqrt(2*5.2e-5/0.10)
# R9: S-band pfd at zenith
out["R9 pfd S-band zenith dBW/m2 (-119.2)"] = 6 - 10*math.log10(4*math.pi*(513e3)**2)
out["R9b brightness formula 513 (6.92)"] = 7+2.5*math.log10(513/550)
# R10: P_disposal and time to 0.90 by constant failure rates (sum of lambdas)
Rs = [0.960, 0.980, 0.990, 0.995, 0.995, 0.998]
lam = -sum(math.log(x) for x in Rs)/2
out["R10 P(2yr) (0.920)"] = math.exp(-2*lam); out["R10 t at 0.90 (2.54)"] = -math.log(0.9)/lam
out["R10 P(3yr) (0.883)"] = math.exp(-3*lam)
# R11: GEO re-orbit
out["R11 GEO dH CR1.5 (255.0)"] = 235+1000*1.5*40/3000
# R12: mean relative speed for two SSO orbits i=97.39, random node difference: MC
rng = np.random.default_rng(0); i = math.radians(97.39); dO = rng.uniform(0, 2*math.pi, 400000)
cosang = math.cos(i)**2 + math.sin(i)**2*np.cos(dO)   # angle between orbit normals
v = math.sqrt(MU/(RE+512.5e3))
out["R12 v_rel SSO-SSO limiting case (< 9923 band mean; 4v/pi = 9684)"] = np.mean(2*v*np.sqrt((1-cosang)/2))
# R13: drag make-up design case: dv/yr = rho v^2/B * v? -> dv/dt = rho v^2/(2B)*... check
v513 = vc; out["R13 drag make-up m/s/yr (7.56)"] = rho(513e3, 1.136)*v513**2/(2*77.9)*YR
# R14: battery discharge time 70% -> 0 at 7.5 W continuous (9.3 h)
out["R14 discharge 7.5 W from 70% h (9.3)"] = 0.7*100/7.5
# R15: disposal residual ATP
out["R15 ATP disposal mean (0.242)"] = 0.07*(2+out["R3 H3a residual mean (1.46)"])
for k_, v_ in out.items(): print(f"{k_:55s} {v_:.6g}")
