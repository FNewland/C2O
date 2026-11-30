"""Minimal SGP4 helpers: TEME -> ECEF via GMST (IAU-82), WGS-84 station, topocentric az/el/range/range-rate."""
import numpy as np
from sgp4.api import Satrec, jday
L1 = '1 68433U 26067T   26277.89093162  .00003925  00000+0  19483-3 0  9993'
L2 = '2 68433  97.4700 234.7214 0007083  51.4103 308.7765 15.18257310 28579'
SAT = Satrec.twoline2rv(L1, L2)
def gmst(jd, fr):
    t = ((jd - 2451545.0) + fr)/36525.0
    g = 67310.54841 + (876600*3600 + 8640184.812866)*t + 0.093104*t*t - 6.2e-6*t**3
    return np.radians((g % 86400)/240.0)
def teme_ecef(jd, fr):
    e, r, v = SAT.sgp4_array(jd, fr)
    th = gmst(jd, fr); c, s = np.cos(th), np.sin(th)
    x = c*r[:, 0] + s*r[:, 1]; y = -s*r[:, 0] + c*r[:, 1]; z = r[:, 2]
    we = 7.292115e-5*1e0
    vx = c*v[:, 0] + s*v[:, 1] + we*y; vy = -s*v[:, 0] + c*v[:, 1] - we*x; vz = v[:, 2]
    return np.c_[x, y, z], np.c_[vx, vy, vz], e
def station(lat, lon, alt_km):
    a, f = 6378.137, 1/298.257223563; e2 = f*(2 - f); la, lo = np.radians(lat), np.radians(lon)
    N = a/np.sqrt(1 - e2*np.sin(la)**2)
    return np.array([(N + alt_km)*np.cos(la)*np.cos(lo), (N + alt_km)*np.cos(la)*np.sin(lo), (N*(1 - e2) + alt_km)*np.sin(la)])
def topo(lat, lon, alt_km, R, V):
    S = station(lat, lon, alt_km); la, lo = np.radians(lat), np.radians(lon)
    E = np.array([-np.sin(lo), np.cos(lo), 0]); Nn = np.array([-np.sin(la)*np.cos(lo), -np.sin(la)*np.sin(lo), np.cos(la)]); U = np.array([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)])
    d = R - S; rng = np.linalg.norm(d, axis=1)
    el = np.degrees(np.arcsin(d @ U/rng)); az = np.degrees(np.arctan2(d @ E, d @ Nn)) % 360
    rr = np.sum(d*V, axis=1)/rng
    return az, el, rng, rr
def subpoint(R):
    a, f = 6378.137, 1/298.257223563; e2 = f*(2 - f)
    lon = np.degrees(np.arctan2(R[:, 1], R[:, 0])); p = np.hypot(R[:, 0], R[:, 1]); lat = np.arctan2(R[:, 2], p*(1 - e2))
    for _ in range(5):
        N = a/np.sqrt(1 - e2*np.sin(lat)**2); lat = np.arctan2(R[:, 2] + e2*N*np.sin(lat), p)
    return np.degrees(lat), lon
