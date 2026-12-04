#!/usr/bin/env python3
"""P2 Chapter 6 -- AIS from orbit: every computed number of the chapter.

(A) AIS timing facts and the SOTDMA delay argument; (B) analytic collision/capture model
and the ITU-R M.2084 benchmark; (C) Monte Carlo check of the analytic model; (D) detection
versus ships in view at 513 km, scenarios; (E) antenna diversity by Monte Carlo, compared
with NorSat-1 (ERIKSEN2019); (F) Arctic revisit and latency from SGP4; (G) GMSK spectrum;
(H) problem answers.  Run: python3 ch06_ais.py
"""
from __future__ import annotations

import json
import math

import numpy as np

import ch05_orbit_util as u

R = {}
RE = float(u.ORBIT["earth_radius_km"])
H = float(u.ORBIT["altitude_km"])
C = u.C_KM_S
MU = 398600.4418
N_REV_DAY = float(u.ORBIT["tle_line2"][52:63])

# ------------------------------------------------------------------ (A) timing
BIT = 1 / 9600.0
SLOT = 60.0 / 2250
SLOT_BITS = 256
BUFFER_BITS = 24
T_TX = (SLOT_BITS - BUFFER_BITS) * BIT
GUARD = SLOT - T_TX


def horizon_range(h, el_deg=0.0):
    e = math.radians(el_deg)
    return math.sqrt((RE + h) ** 2 - (RE * math.cos(e)) ** 2) - RE * math.sin(e)


d_min, d_max = H, horizon_range(H)
R["A_timing"] = {
    "slot_ms": SLOT * 1e3, "bits_per_slot_check": SLOT / BIT, "t_tx_ms": T_TX * 1e3,
    "guard_ms": GUARD * 1e3, "guard_range_km": GUARD * C,
    "delay_nadir_ms": d_min / C * 1e3, "delay_horizon_ms": d_max / C * 1e3,
    "delay_spread_ms": (d_max - d_min) / C * 1e3, "delay_spread_bits": (d_max - d_min) / C / BIT,
    "delay_spread_950_ms": (horizon_range(950.0) - 950.0) / C * 1e3,
    "msg1_bits_data": 168, "msg27_bits_data": 96,
    "slots_per_min_both_channels": 2 * 2250,
    "ships_for_full_load_7s": 2250 / (60.0 / 7.0 / 2),
}

# ------------------------------------------------------------------ (B) analytic model
REQ_DU = 10.0          # dB capture threshold, ITU-M2084
DT_REPORT = 7.0        # s, Class A average reporting interval used by ITU-M2084 (Table 4 average)
M_PER_CH = 60.0 / DT_REPORT / 2   # msgs/min/channel: ships alternate AIS 1 and AIS 2
NTH = 400              # theta grid


def cap_grid(h):
    lam = math.acos(RE / (RE + h))
    th = (np.arange(NTH) + 0.5) * lam / NTH
    w = np.sin(th)
    w = w / w.sum()                                 # uniform over the spherical cap
    d = np.sqrt(RE**2 + (RE + h) ** 2 - 2 * RE * (RE + h) * np.cos(th))
    return lam, th, w, d


def p_msg_profile(n_ships, h, m=M_PER_CH, gain_db=None, du=REQ_DU, capture=True):
    """Message success probability vs Earth central angle of the wanted ship."""
    lam, th, w, d = cap_grid(h)
    tau = d / C
    pr = -20 * np.log10(d) + (gain_db(th, d) if gain_db else 0.0)
    dtau = tau[None, :] - tau[:, None]              # interferer minus wanted
    v = 1.0 + (dtau > GUARD) + (dtau < -GUARD)
    if capture:
        survive = (pr[:, None] - pr[None, :]) >= du
        v = v * (~survive)
    mu = (n_ships - 1) * (m / 2250.0) * (v * w[None, :]).sum(1)
    return th, w, np.exp(-mu), lam


def pass_detection(n_ships, h, m=M_PER_CH, **kw):
    """Mean fraction of ships detected in one pass (ships uniform across the swath)."""
    th, w, p, lam = p_msg_profile(n_ships, h, m, **kw)
    a = RE + h
    period = 2 * math.pi * math.sqrt(a**3 / MU)
    rate = 2 * m / 60.0                             # msgs/s, both channels
    psis = (np.arange(200) + 0.5) * lam / 200
    pd = []
    for psi in psis:
        amax = math.acos(math.cos(lam) / math.cos(psi))
        al = np.linspace(-amax, amax, 401)
        thk = np.arccos(np.clip(np.cos(psi) * np.cos(al), -1, 1))
        pk = np.interp(thk, th, p)
        dt = (al[1] - al[0]) / (2 * math.pi) * period
        lnq = rate * dt * np.log(np.clip(1 - pk, 1e-300, 1)).sum()
        pd.append(1 - math.exp(lnq))
    pd = np.array(pd)
    wpsi = np.cos(psis)                             # strip area weighting
    return float((pd * wpsi).sum() / wpsi.sum()), float(np.sum(p * w))


def n_at(target, h, **kw):
    lo, hi = 10, 20000
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if pass_detection(mid, h, **kw)[0] > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


n80_950 = n_at(0.8, 950.0)
n80_950_nocap = n_at(0.8, 950.0, capture=False)
n80_513 = n_at(0.8, H)
n80_513_nocap = n_at(0.8, H, capture=False)
R["B_model"] = {
    "n80_950_km": n80_950, "n80_950_no_capture": n80_950_nocap,
    "published_m2084": 1420, "rel_diff_950": (n80_950 - 1420) / 1420,
    "n80_513_km": n80_513, "n80_513_no_capture": n80_513_nocap,
    "msg_success_mean_513_at_1000": pass_detection(1000, H)[1],
    "footprint_area_ratio_950_513": (1 - RE / (RE + 950)) / (1 - RE / (RE + H)),
}


def m2084_formula(target=0.8, tau=0.0267, dT=7.0, k=1.6, tvis=818.0):
    p11 = 1 - k * (tau / dT) / 2
    M = tvis / dT
    lhs = 1 - (1 - target) ** (1 / M)
    return 1 + math.log(lhs) / math.log(p11), p11, M


def k_effective(h):
    lam, th, w, d = cap_grid(h)
    tau = d / C
    dtau = tau[None, :] - tau[:, None]
    v = 1.0 + (dtau > GUARD) + (dtau < -GUARD)
    return float((v * w[None, :] * w[:, None]).sum())


def mean_visibility_s(h):
    lam = math.acos(RE / (RE + h))
    a = RE + h
    period = 2 * math.pi * math.sqrt(a**3 / MU)
    psis = (np.arange(400) + 0.5) * lam / 400
    tv = np.array([2 * math.acos(math.cos(lam) / math.cos(p)) / (2 * math.pi) * period for p in psis])
    return float((tv * np.cos(psis)).sum() / np.cos(psis).sum()), float(tv[0])


n_f, p11, Mm = m2084_formula()
R["B_m2084_reproduction"] = {"n80_formula": n_f, "p11": p11, "messages_per_pass": Mm, "published": 1420,
                             "rel_diff": (n_f - 1420) / 1420,
                             "k_eff_950": k_effective(950.0), "k_eff_513": k_effective(H), "k_m2084": 1.6,
                             "mean_vis_950_s": mean_visibility_s(950.0)[0], "max_vis_950_s": mean_visibility_s(950.0)[1],
                             "mean_vis_513_s": mean_visibility_s(H)[0], "max_vis_513_s": mean_visibility_s(H)[1],
                             "m2084_vis_s": 818.0,
                             "n80_formula_at_513_with_mean_vis": m2084_formula(tvis=mean_visibility_s(H)[0], k=k_effective(H))[0]}

# ------------------------------------------------------------------ (C) Monte Carlo check
rng = np.random.default_rng(20261201)


def mc_msg_success(n_ships, h, trials=40000, m=M_PER_CH):
    lam, th, w, d = cap_grid(h)
    cdf = np.cumsum(w)
    def draw(k):
        idx = np.searchsorted(cdf, rng.random(k))
        return d[np.minimum(idx, NTH - 1)]
    ok = 0
    p_slot = m / 2250.0
    for _ in range(trials):
        d0 = draw(1)[0]
        # interferers in slots k-1, k, k+1: each of the other ships independently occupies each slot
        cnt = rng.binomial(n_ships - 1, p_slot, size=3)
        good = True
        for j, c in zip((-1, 0, 1), cnt):
            if c == 0:
                continue
            di = draw(c)
            start = j * SLOT + (di - d0) / C
            overl = np.abs(start) < T_TX
            if np.any(overl & ((-20 * np.log10(d0)) - (-20 * np.log10(di)) < REQ_DU)):
                good = False
                break
        ok += good
    return ok / trials


for nn in (500, 1500):
    R.setdefault("C_mc_check", {})[f"N{nn}"] = {
        "analytic": pass_detection(nn, H)[1], "monte_carlo": mc_msg_success(nn, H)}

# ------------------------------------------------------------------ (D) scenarios at 513 km
SCEN = {"canadian_arctic_summer": 150, "north_atlantic": 1500, "busy_regional": 3000}  # [ASSUMPTION]
curve_n = [100, 250, 500, 1000, 1500, 2000, 3000, 4000, 6000]
R["D_curve"] = {str(n): {"pd_513": pass_detection(n, H)[0], "pd_950": pass_detection(n, 950.0)[0],
                         "pmsg_513": pass_detection(n, H)[1]} for n in curve_n}
dense = np.unique(np.round(np.geomspace(50, 8000, 40)))
R["D_dense"] = {"n": dense.tolist(), "pd_513": [pass_detection(n, H)[0] for n in dense],
                "pd_950": [pass_detection(n, 950.0)[0] for n in dense],
                "pmsg_513": [pass_detection(n, H)[1] for n in dense]}
R["D_scenarios"] = {k: {"ships": n, "pd": pass_detection(n, H)[0], "pmsg": pass_detection(n, H)[1]}
                    for k, n in SCEN.items()}
# density form for problem 4: N(h) = density * footprint area
A513 = 2 * math.pi * RE**2 * (1 - RE / (RE + H))
dens_na = SCEN["north_atlantic"] / A513
def n80_vs_alt(h):
    return n_at(0.8, h) - dens_na * 2 * math.pi * RE**2 * (1 - RE / (RE + h))
lo, hi = 200.0, 2000.0
f_lo = n80_vs_alt(lo)
for _ in range(30):
    mid = 0.5 * (lo + hi)
    if (n80_vs_alt(mid) > 0) == (f_lo > 0):
        lo = mid
    else:
        hi = mid
R["D_altitude"] = {"density_na_per_km2": dens_na, "alt_where_na_hits_80pct_km": 0.5 * (lo + hi),
                   "pd_na_at_513": R["D_scenarios"]["north_atlantic"]["pd"]}

# ------------------------------------------------------------------ (E) diversity Monte Carlo
P_SHIP_DBM = 10 * math.log10(12.5e3) - 3.0          # A1 (EIRP 37.97 dBm)
F = 161.975e6
LAMBDA_M = 299792458.0 / F
N_DBM = 10 * math.log10(1.380649e-23 * 344.7 * 25e3) + 30


def pr_dbm(d_km, g_db, pol):
    return P_SHIP_DBM - 20 * np.log10(4 * math.pi * d_km * 1e3 / LAMBDA_M) + g_db + 10 * np.log10(np.maximum(pol, 1e-6))


def f_half2(cos_a):
    s2 = np.maximum(1 - cos_a**2, 1e-12)
    return np.cos(math.pi / 2 * cos_a) ** 2 / s2


def geom_draw(k, h):
    lam, th, w, d = cap_grid(h)
    cdf = np.cumsum(w)
    idx = np.minimum(np.searchsorted(cdf, rng.random(k)), NTH - 1)
    thk, dk = th[idx], d[idx]
    eta = np.arcsin(np.clip(RE * np.sin(thk) / dk, -1, 1))   # nadir angle
    phi = rng.random(k) * 2 * math.pi
    # half-wave dipole pattern, directivity 1.641 (2.15 dBi), the model of Chapter 3
    cz = -np.cos(eta)                       # cosine of the angle from the +Z axis
    cx = np.sin(eta) * np.cos(phi)          # cosine of the angle from the +X axis
    gz = 1.641 * f_half2(cz)
    gx = 1.641 * f_half2(cx)
    return dk, 10 * np.log10(np.maximum(gx, 1e-6)), 10 * np.log10(np.maximum(gz, 1e-6))


def mc_diversity(n_ships, h=H, trials=30000, randpol=True):
    p_slot = M_PER_CH / 2250.0
    succ = {"iso": 0, "x": 0, "z": 0, "xz": 0}
    for _ in range(trials):
        d0, gx0, gz0 = geom_draw(1, h)
        pol0 = rng.random(2) if randpol else np.array([0.5, 0.5])
        polx0, polz0 = (np.cos(pol0 * math.pi) ** 2) if randpol else pol0
        cnt = rng.binomial(n_ships - 1, p_slot, size=3)
        ints = []
        for j, c in zip((-1, 0, 1), cnt):
            if c == 0:
                continue
            di, gxi, gzi = geom_draw(c, h)
            start = j * SLOT + (di - d0[0]) / C
            m = np.abs(start) < T_TX
            if m.any():
                pp = rng.random((2, m.sum()))
                pols = (np.cos(pp * math.pi) ** 2) if randpol else np.full((2, m.sum()), 0.5)
                ints.append((di[m], gxi[m], gzi[m], pols))
        def ok(g0, pol, which):
            s = pr_dbm(d0[0], g0, pol)
            if s - N_DBM < 10.0:
                return False
            if not ints:
                return True
            tot = 0.0
            for di, gxi, gzi, pols in ints:
                g = {"iso": np.zeros_like(gxi), "x": gxi, "z": gzi}[which]
                pi = pols[0] if which in ("iso", "x") else pols[1]
                tot += np.sum(10 ** (pr_dbm(di, g, pi) / 10))
            return s - 10 * math.log10(tot) >= REQ_DU
        oi = ok(0.0, polx0, "iso")
        ox = ok(gx0[0], polx0, "x")
        oz = ok(gz0[0], polz0, "z")
        succ["iso"] += oi
        succ["x"] += ox
        succ["z"] += oz
        succ["xz"] += (ox or oz)
    return {k: v / trials for k, v in succ.items()}


div = {}
for nn in (150, 1500, 3000):
    div[str(nn)] = mc_diversity(nn)
    div[str(nn)]["ratio_xz_over_x"] = div[str(nn)]["xz"] / div[str(nn)]["x"]
div["1500_fixedpol"] = mc_diversity(1500, randpol=False)
div["1500_fixedpol"]["ratio_xz_over_x"] = div["1500_fixedpol"]["xz"] / div["1500_fixedpol"]["x"]
MV = mean_visibility_s(H)[0] * 2 * M_PER_CH / 60.0      # messages per ship per pass (both channels)
for key in ("150", "1500", "3000"):
    for b in ("x", "xz"):
        div[key]["pd_" + b] = 1 - (1 - div[key][b]) ** MV
    div[key]["ships_ratio_xz_over_x"] = div[key]["pd_xz"] / div[key]["pd_x"]
div["messages_per_ship_per_pass"] = MV
R["E_diversity"] = div
R["E_norsat"] = {"msgs_ratio_two_vs_one_med": 2525 / 1383, "ships_ratio_two_vs_one_med": 983 / 649,
                 "msgs_ratio_two_vs_one_natl": 18051 / 11032, "ships_ratio_two_vs_one_natl": 496 / 491}

# ------------------------------------------------------------------ (F) Arctic revisit, latency
TARGET = (70.0, -135.0)                              # Beaufort Sea [choice]
DT = 10.0
t = np.arange(0.0, 48 * 3600.0, DT)
r, _ = u.propagate(t)
tgt = u.site_ecef(*TARGET)
el_t = u.elevation_deg(r, tgt, u.up_vector(*TARGET))
pt = u.passes(t, el_t, 0.0)
pt5 = u.passes(t, el_t, 5.0)
starts = np.array([p[0] for p in pt])
ends = np.array([p[1] for p in pt])
gaps = (starts[1:] - ends[:-1]) / 60
# station visibility (union) for latency
st_any = np.zeros_like(t, bool)
for s in u.ORBIT["ground_stations"]:
    el = u.elevation_deg(r, u.site_ecef(s["lat_deg"], s["lon_deg"], s["alt_km"]), u.up_vector(s["lat_deg"], s["lon_deg"]))
    st_any |= el >= s["min_elevation_deg"]
# check: Inuvik with its 5 deg mask must give the O1 log's 10.5 passes/day
inv = [s for s in u.ORBIT["ground_stations"] if s["name"] == "Inuvik"][0]
el_inv = u.elevation_deg(r, u.site_ecef(inv["lat_deg"], inv["lon_deg"], inv["alt_km"]), u.up_vector(inv["lat_deg"], inv["lon_deg"]))
n_inv = len(u.passes(t, el_inv, 5.0)) / 2
# latency: for every sample with the target in view, time to the next sample with a station in view
idx_st = np.where(st_any)[0]
lat_s = []
for i in np.where(el_t >= 0.0)[0]:
    j = idx_st[np.searchsorted(idx_st, i)] if np.searchsorted(idx_st, i) < len(idx_st) else None
    if j is not None:
        lat_s.append((j - i) * DT)
lat_s = np.array(lat_s)
# random-time latency over the whole orbit (detections anywhere)
lat_all = []
for i in range(0, len(t), 6):
    k = np.searchsorted(idx_st, i)
    if k < len(idx_st):
        lat_all.append((idx_st[k] - i) * DT)
lat_all = np.array(lat_all)
_inv_e = u.site_ecef(inv["lat_deg"], inv["lon_deg"]); _t_e = u.site_ecef(*TARGET)
dist_inv_target_km = float(6371.0 * math.acos(np.clip(_inv_e @ _t_e / np.linalg.norm(_inv_e) / np.linalg.norm(_t_e), -1, 1)))
R["F_arctic"] = {"inuvik_target_distance_km": dist_inv_target_km,
    "target_lat_lon": TARGET, "passes_per_day_0deg": len(pt) / 2, "passes_per_day_5deg": len(pt5) / 2,
    "mean_pass_min": float(np.mean(ends - starts + DT)) / 60,
    "coverage_min_per_day": float((el_t >= 0).sum() * DT / 2 / 60),
    "coverage_fraction": float((el_t >= 0).mean()),
    "gap_median_min": float(np.median(gaps)), "gap_max_min": float(gaps.max()),
    "check_inuvik_passes_5deg": n_inv, "check_o1_inuvik": 10.5,
    "latency_from_target_median_min": float(np.median(lat_s)) / 60,
    "latency_from_target_p95_min": float(np.percentile(lat_s, 95)) / 60,
    "fraction_target_samples_with_station_in_view": float(np.mean(lat_s == 0)),
    "latency_anywhere_mean_min": float(np.mean(lat_all)) / 60,
    "latency_anywhere_median_min": float(np.median(lat_all)) / 60,
    "latency_anywhere_max_min": float(np.max(lat_all)) / 60,
}

# ------------------------------------------------------------------ (G) GMSK occupied bandwidth
def gmsk_baseband(bits, bt, sps=32):
    tb = np.arange(-2, 2, 1 / sps)
    sig = math.sqrt(math.log(2)) / (2 * math.pi * bt)
    g = np.exp(-tb**2 / (2 * sig**2))
    g = g / g.sum() * 0.5 * math.pi / sps   # each bit advances the phase by pi/2 (h = 0.5)
    nrz = np.repeat(2 * np.array(bits) - 1, sps)
    ph = np.cumsum(np.convolve(nrz, g, mode="same"))
    return np.exp(1j * ph), sps


bits = rng.integers(0, 2, 20000)
_x1, _s1 = gmsk_baseband(np.ones(200, int), 0.4)
phase_per_bit = float(np.angle(_x1[100 * _s1 + _s1] / _x1[100 * _s1]))
obw = {}
for bt in (0.4, 0.5):
    x, sps = gmsk_baseband(bits, bt)
    fs = 9600 * sps
    X = np.abs(np.fft.fftshift(np.fft.fft(x * np.hanning(len(x))))) ** 2
    f = np.fft.fftshift(np.fft.fftfreq(len(x), 1 / fs))
    cs = np.cumsum(X) / X.sum()
    obw[str(bt)] = float(f[np.searchsorted(cs, 0.995)] - f[np.searchsorted(cs, 0.005)])
R["G_gmsk"] = {"obw99_hz": obw, "obw99_plus_doppler_hz": obw["0.4"] + 2 * 3810.0,
               "check_msk_99pct_1p18_rb_hz": 1.18 * 9600, "check_phase_per_bit_rad": phase_per_bit}

# ------------------------------------------------------------------ (G2) message 27 on channels 75/76
M27_BITS = 96 + 8 + 24 + 8 + 16 + 8          # data + ramp + training + flags + CRC (no stuffing)
T27 = M27_BITS * BIT
GUARD27 = SLOT - T27
M27_PER_CH = 1 / 3.0                         # msgs/min/channel [ASSUMPTION]: one per 3 min on each long-range channel
def m27(n):
    mu = (n - 1) * (M27_PER_CH / 2250.0) * 1.0       # guard > delay spread: same-slot collisions only
    p = math.exp(-mu)
    msgs = 2 * mean_visibility_s(H)[0] / 180.0
    return p, 1 - (1 - p) ** msgs, msgs
R["G2_msg27"] = {"bits": M27_BITS, "t_tx_ms": T27 * 1e3, "guard_ms": GUARD27 * 1e3,
                 "guard_exceeds_delay_spread": GUARD27 > (d_max - d_min) / C,
                 "pmsg_1500": m27(1500)[0], "pd_1500": m27(1500)[1], "msgs_per_pass": m27(1500)[2],
                 "pmsg_3000": m27(3000)[0], "pd_3000": m27(3000)[1]}

# ------------------------------------------------------------------ (H) problems
R["H_problems"] = {
    "p1_msgs_12h_10s": 12 * 3600 / 10, "p1_fraction_needed": 1 / (12 * 3600 / 10),
    "p2_pd_3000_513": pass_detection(3000, H)[0],
    "p1_msgs_12h_7s": 12 * 3600 / 7,
    "p4_alt_km": R["D_altitude"]["alt_where_na_hits_80pct_km"],
    "p5_freq_resolution_hz": 1 / T_TX,
    "p5_doppler_span_hz": 2 * 3810.0,
    "p5_bins_across_span": 2 * 3810.0 * T_TX,
    "p6_latency_mean_min": R["F_arctic"]["latency_anywhere_mean_min"],
}

if __name__ == "__main__":
    out = json.dumps(R, indent=1, default=float)
    (u.HERE / "ch06_ais.json").write_text(out)
    print(out)
