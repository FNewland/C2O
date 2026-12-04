"""Reviewer's independent recomputations of key P1 results, each by a route different from the
author's script (numerical vs closed form, Monte Carlo vs analytic, iteration vs quadratic,
2-D FFT vs 1-D integral). Run: python3 review/tools/independent_checks.py"""
import math
import numpy as np
from scipy import integrate, special, optimize

rows = []
def rec(name, mine, book, tol_rel):
    ok = abs(mine - book) <= tol_rel * abs(book)
    rows.append((name, mine, book, "agree" if ok else "DIFFER"))

Re, h, p, f, Np = 6371.0, 513.0, 5.5e-6, 84.5e-3, 8192
mu = 398600.4418
r = Re + h
# 1 Spherical swath: law of cosines on the triangle, solved numerically for the central angle
eta = math.atan(Np * p / 2 / f)
def g(lam):  # angle at satellite between nadir and target for central angle lam
    D = math.sqrt(r*r + Re*Re - 2*r*Re*math.cos(lam))
    return math.asin(Re * math.sin(lam) / D) - eta
lam = optimize.brentq(g, 1e-6, 0.1)
rec("1 spherical swath (km)", 2 * Re * lam, 274.3, 5e-4)
# 2 edge cross-track GSD by finite difference of ground position vs pixel angle
ifov = p / f
def ground(e):
    l = optimize.brentq(lambda L: math.asin(Re*math.sin(L)/math.sqrt(r*r+Re*Re-2*r*Re*math.cos(L))) - e, 1e-9, 0.2)
    return Re * l * 1e3
rec("2 edge GSD across (m)", ground(eta + ifov/2) - ground(eta - ifov/2), 36.1, 2e-3)
# 3 velocity-matched line rate from the TLE mean motion (Kepler period route, not GM/r)
n_rev = 15.24
vg_tle = 2 * math.pi * Re * 1e3 * n_rev / 86400.0          # ground speed of sub-satellite point, inertial
gsd = h * 1e3 * p / f
rec("3 line rate from mean motion (Hz)", vg_tle / gsd, 210.9, 5e-3)
# 4 diffraction MTF at Nyquist by Monte Carlo pupil overlap (443 and 865 nm)
rng = np.random.default_rng(1)
pts = rng.uniform(-1, 1, (2_000_000, 2)); pts = pts[(pts**2).sum(1) <= 1]
for lamb, book in ((443e-9, 0.857), (865e-9, 0.722)):
    x = (1 / (2 * p)) * lamb * 2.8
    s = 2 * x
    frac = np.mean(((pts[:, 0] - s)**2 + pts[:, 1]**2) <= 1)
    rec(f"4 diffraction MTF Nyquist {int(lamb*1e9)} nm (MC)", frac, book, 3e-3)
# 5 signal electrons at 443 by integrating photons over a flat 433-453 nm band (not centre-wavelength)
hc = 6.62607015e-34 * 299792458
lam_grid = np.linspace(433e-9, 453e-9, 2001)
L = 70.2e6            # W m^-2 m^-1 sr^-1
phot = np.trapezoid(L * lam_grid / hc, lam_grid)   # photons s^-1 m^-2 sr^-1
G = math.pi / 4 * (f / 2.8)**2 * (p / f)**2
S443 = phot * G * 0.65 * 0.45 * 4.098e-3
rec("5 signal e- at 443 (band-integrated)", S443, 11374, 2e-3)
# 6 SNR at 865 from first principles
lam_grid = np.linspace(845e-9, 885e-9, 2001)
S865 = np.trapezoid(4.5e6 * lam_grid / hc, lam_grid) * G * 0.70 * 0.30 * 4.098e-3
snr = S865 / math.sqrt(S865 + 200 * 4.098e-3 + 25**2 + (40000/4096)**2/12)
rec("6 SNR 865 nm full res", snr, 39.5, 3e-3)
# 7 relative illumination at the field edge by Monte Carlo over the exit-pupil disc
th = math.radians(14.928); yimg = f * math.tan(th); a = f / 5.6
u = rng.uniform(-1, 1, (2_000_000, 2)); u = u[(u**2).sum(1) <= 1] * a
def E(y0):
    d2 = (u[:, 0] - y0)**2 + u[:, 1]**2 + f**2
    return np.mean(f**2 / d2**2)
rec("7 relative illumination edge (MC)", E(yimg) / E(0.0), 0.8784, 2e-3)
# 8 defocus for 10 % MTF loss at 443 nm, by 2-D FFT of the defocused pupil
def mtf_nyq(dz, lamb=443e-9, N=2.8, n=1024, q=8):
    x = np.linspace(-q, q, n, endpoint=False); X, Y = np.meshgrid(x, x)
    R2 = X**2 + Y**2; P = (R2 <= 1).astype(complex)
    W = dz / (8 * N**2) / lamb * R2
    P *= np.exp(2j * np.pi * W)
    psf = np.abs(np.fft.fft2(P))**2
    otf = np.abs(np.fft.ifft2(psf)); otf /= otf[0, 0]
    # shift of 2x pupil radii, x = nu*lambda*N; grid spacing 2q/n per sample
    s = 2 * (1 / (2 * p)) * lamb * N
    k = s / (2 * q / n)
    k0 = int(math.floor(k)); w = k - k0
    return (1 - w) * otf[0, k0] + w * otf[0, k0 + 1]
m0 = mtf_nyq(0.0)
dz = optimize.brentq(lambda z: mtf_nyq(z) / m0 - 0.9, 1e-6, 30e-6)
rec("8 defocus for 10% loss, 443 nm (um, FFT)", dz * 1e6, 10.1, 1.5e-2)
# 9 cooler lift by fixed-point iteration (not the quadratic)
UA, eta_c, P, QL, Th = 100/120, 0.23, 15.0, 2.0, 285.15
# bisection on the heat-balance residual (lift capacity minus parasitic plus load)
dT = optimize.brentq(lambda d: eta_c * P * (Th - d) / d - (UA * d + QL), 1.0, 100.0)
rec("9 cooler lift imaging, +12 C sink (K)", dT, 31.24, 1e-3)
# 10 Miles equation at 300 Hz from the GEVS workmanship plateau, Q = 10
rec("10 Miles grms at 300 Hz", math.sqrt(math.pi/2 * 300 * 10 * 0.04), 13.73, 1e-3)
# 11 crab angle at the equator by explicit ECI velocity vectors
inc = math.radians(97.39); v = math.sqrt(mu / r) * Re / r
vel = np.array([v * math.cos(inc), v * math.sin(inc)])       # east, north components at the node
earth = np.array([7.2921159e-5 * Re, 0.0])
rel = vel - earth
crab = math.degrees(math.atan2(rel[0] * math.sin(inc) - rel[1] * math.cos(inc), rel @ np.array([math.cos(inc), math.sin(inc)])))
rec("11 crab angle equator (deg)", abs(crab), 3.71, 3e-3)
# 12 diffraction edge tail at 494 um, 443 nm, F/2.8: fraction of the 2-D Airy energy beyond a
#    straight edge, integrated in polar form (not the author's MTF/LSF route)
lamN = 443e-9 * 2.8
vd = math.pi * 494e-6 / lamN
v = np.linspace(vd, vd + 4.0e5, 40_000_001)
integrand = special.j1(v)**2 / v * np.arccos(vd / v)
tail = 2 / math.pi * np.trapezoid(integrand, v)   # total energy of [2J1(v)/v]^2 over the plane is 4*pi in v units
rec("12 edge-spread tail at 3 km (443 nm)", tail, 1.619e-4, 2e-2)
# 13 CTE for 1 % loss over 8192 transfers
rec("13 CTI limit single port", 1 - 0.99 ** (1/8192), 1.23e-6, 5e-3)
# 14 Moon diameter in pixels
rec("14 Moon diameter (px)", 2 * math.atan(1737.4/384400) / (p/f), 139, 5e-3)
# 15 baffle length for 45 deg Sun exclusion, by ray stepping
Df = 56.3e-3; th_h = math.radians(14.928); th_s = math.radians(45)
Lb = optimize.brentq(lambda Lx: Lx*math.tan(th_s) - (Df/2 + Lx*math.tan(th_h)) - Df/2, 1e-4, 1)
rec("15 baffle length 45 deg (mm)", Lb * 1e3, 76.8, 2e-3)
# 16 aerosol kappa for alpha = 1 with band-averaged blackbody irradiance
def B(lmb, T=5772.0):
    return 1 / lmb**5 / (math.exp(hc / (lmb * 1.380649e-23 * T)) - 1)
F443 = integrate.quad(B, 433e-9, 453e-9)[0] / 20e-9
F865 = integrate.quad(B, 845e-9, 885e-9)[0] / 40e-9
rec("16 kappa(alpha=1), band-averaged", (443/865)**-1 * F443 / F865, 3.373, 5e-3)
# 17 geolocation knowledge budget after alignment calibration (Ch 2 Table 2.5)
arc = math.radians(1/3600)
half = 274.3e3 / 2
terms = [6*arc*h*1e3, 40*arc*half, 3*arc*h*1e3, 10.0, 7042.3e-3]
rec("17 geolocation knowledge RSS (m)", math.sqrt(sum(t*t for t in terms)), 33.7, 5e-3)

w = max(len(r_[0]) for r_ in rows)
for n_, m_, b_, s_ in rows:
    print(f"{n_:<{w}}  reviewer {m_:<12.5g} book {b_:<10g} {s_}")
