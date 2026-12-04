#!/usr/bin/env python3
"""P2 RF Payloads -- baseline check.

Loads the EOSAT-1 values this volume rests on from sim/configs/eosat1/ and
the O1 number log, adds the proposed RF-payload extensions (EOSAT1_EXTENSIONS.md,
marked EXT below), and computes the six headline numbers of the plan. Each
headline is checked by an independent route (second method, limiting case or
published benchmark), and the script prints both.

Run from anywhere:  python3 analysis/00_baseline_check.py [--json]
Dependencies: Python 3.9+, PyYAML, numpy (stdlib otherwise).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
REPO = VOL.parents[1]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"
NUMBER_LOG = REPO / "books" / "O1-spacecraft-mission-operations" / "NUMBER_LOG.md"

C = 299_792_458.0            # m/s
K_DB = -228.6                # dBW/K/Hz, Boltzmann constant in dB
MU = 398_600.4418            # km^3/s^2 (WGS-84); sim uses 398600.8 (WGS-72), 1 ppm apart


def load_yaml(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def number_log_value(label: str) -> str:
    """Return the Value cell of the NUMBER_LOG row whose Quantity starts with label."""
    for line in NUMBER_LOG.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1].startswith(label):
            return cells[2]
    raise KeyError(label)


def fspl_db(f_hz: float, d_m: float) -> float:
    return 20.0 * math.log10(4.0 * math.pi * d_m * f_hz / C)


def fspl_linear_check_db(f_hz: float, d_m: float) -> float:
    """Second route: Friis in linear units, Pr/Pt = Gt Gr (lambda / 4 pi d)^2 with Gt=Gr=1."""
    lam = C / f_hz
    ratio = (lam / (4.0 * math.pi * d_m)) ** 2
    return -10.0 * math.log10(ratio)


def slant_range_km(h_km: float, re_km: float, elev_deg: float) -> float:
    e = math.radians(elev_deg)
    return math.sqrt((re_km + h_km) ** 2 - (re_km * math.cos(e)) ** 2) - re_km * math.sin(e)


# ---------------------------------------------------------------- baseline inputs
orbit = load_yaml("orbit.yaml")
ttc = load_yaml("subsystems/ttc.yaml")
payload = load_yaml("subsystems/payload.yaml")
eps = load_yaml("subsystems/eps.yaml")

H_KM = float(orbit["altitude_km"])                 # 513.0
RE_KM = float(orbit["earth_radius_km"])            # 6371.0
N_REV_DAY = float(orbit["tle_line2"][52:63])       # 15.24
tiers = {t["name"]: t["bps"] for t in ttc["tm_rate_tiers"]}
STORE_MB = float(payload["total_storage_mb"])      # 20000
PASSES_PER_DAY = float(number_log_value("Passes per day, all stations"))
PASS_MEAN_MIN = float(number_log_value("Pass duration, mean"))
nominal_row = number_log_value("nominal — worst-beta")
GEN_W, LOAD_W, MARGIN_W = (float(x) for x in re.findall(r"[-+]?\d+\.\d+", nominal_row)[:3])

# semi-major axis from mean motion (Kepler), as NUMBER_LOG does
n_rad_s = N_REV_DAY * 2.0 * math.pi / 86400.0
A_KM = (MU / n_rad_s ** 2) ** (1.0 / 3.0)
V_KM_S = math.sqrt(MU / A_KM)

# ---------------------------------------------------------------- extensions (EXT)
EXT = {
    "ais_f_hz": 161.975e6,          # AIS 1 (ITU-R M.1371-5, Annex 7 channel 87B)
    "ais_f2_hz": 162.025e6,         # AIS 2 (channel 88B)
    "adsb_f_hz": 1090e6,            # ITU-R M.2413
    # ship side [ASSUMPTION]: Class A 12.5 W, 3 dB feeder loss, 0 dBi toward the
    # satellite, 3 dB polarisation loss (vertical whip vs spacecraft monopole).
    "ship_p_dbm": 10 * math.log10(12.5e3),
    "ship_feeder_db": 3.0,
    "ship_gain_dbi": 0.0,
    "pol_loss_db": 3.0,
    # EOSAT-1 AIS antenna [EXT]: deployable quarter-wave tape monopole, 0 dBi
    "sc_ais_gain_dbi": 0.0,
    # receiver [EXT]: PSA4-5043+ class LNA, NF 0.75 dB; antenna sees Earth at 290 K
    "lna_nf_db": 0.75,
    "t_ant_k": 290.0,
    "ais_bw_hz": 25e3,               # 25 kHz channel
    "ais_req_cn_db": 10.0,           # [ASSUMPTION] GMSK, ~20 % PER, no collisions
    # payload electronics [EXT, estimated]: SDR (AD9361-class RFIC + FPGA) + 2 LNAs
    "ais_payload_w": 3.5,
    # decoded message record [ASSUMPTION]: 168-bit payload + time/freq/RSSI tags
    "msg_bytes": 48,
    "msgs_per_day": 1.0e6,           # [ASSUMPTION] order of NorSat-class counts, to be confirmed
    # raw IQ snapshot [EXT]: 2 channels x 48 kS/s complex x 2 x 16 bit
    "iq_bytes_s": 2 * 48e3 * 2 * 2,
    # ADS-B what-if [ASSUMPTION]: 3 dBi nadir patch
    "sc_adsb_gain_dbi": 3.0,
}

results = {}

# ---------------------------------------------------------------- H1 AIS link
r_nadir_km = H_KM
r_hor_km = slant_range_km(H_KM, RE_KM, 0.0)
eirp_ship_dbm = EXT["ship_p_dbm"] - EXT["ship_feeder_db"] + EXT["ship_gain_dbi"]
t_lna = 290.0 * (10 ** (EXT["lna_nf_db"] / 10) - 1)
t_sys = EXT["t_ant_k"] + t_lna
n_dbm = K_DB + 10 * math.log10(t_sys) + 10 * math.log10(EXT["ais_bw_hz"]) + 30


def ais_pr_dbm(r_km: float, g_sc: float) -> float:
    return eirp_ship_dbm - EXT["pol_loss_db"] - fspl_db(EXT["ais_f_hz"], r_km * 1e3) + g_sc


pr_nadir = ais_pr_dbm(r_nadir_km, EXT["sc_ais_gain_dbi"])
pr_hor = ais_pr_dbm(r_hor_km, EXT["sc_ais_gain_dbi"])
# Check A: FSPL by Friis in linear units
chk_fspl = abs(fspl_db(EXT["ais_f_hz"], r_hor_km * 1e3) - fspl_linear_check_db(EXT["ais_f_hz"], r_hor_km * 1e3))
# Check B: benchmark geometry of Report ITU-R M.2084 (950 km, 1.6 dBi at horizon): published -111.7 dBm
r_hor_950 = slant_range_km(950.0, RE_KM, 0.0)
pr_m2084 = ais_pr_dbm(r_hor_950, 1.6)
results["H1"] = {
    "slant_range_horizon_km": r_hor_km,
    "pr_nadir_dbm": pr_nadir, "pr_horizon_dbm": pr_hor,
    "t_sys_k": t_sys, "noise_dbm_25khz": n_dbm,
    "cn_nadir_db": pr_nadir - n_dbm, "cn_horizon_db": pr_hor - n_dbm,
    "margin_horizon_db": pr_hor - n_dbm - EXT["ais_req_cn_db"],
    "check_fspl_two_routes_db": chk_fspl,
    "check_m2084_model_dbm": pr_m2084, "check_m2084_published_dbm": -111.7,
    "check_nadir_minus_horizon_db": pr_nadir - pr_hor,
    "check_20log_range_ratio_db": 20 * math.log10(r_hor_km / r_nadir_km),
}

# ---------------------------------------------------------------- H2 footprint
lam = math.acos(RE_KM / (RE_KM + H_KM))            # Earth central angle to horizon
area = 2 * math.pi * RE_KM ** 2 * (1 - math.cos(lam))
# Check: numerical integration of the spherical cap
th = np.linspace(0.0, lam, 200001)
area_num = 2 * math.pi * RE_KM ** 2 * np.trapezoid(np.sin(th), th)
earth_frac = area / (4 * math.pi * RE_KM ** 2)
results["H2"] = {
    "central_angle_deg": math.degrees(lam),
    "ground_radius_km": RE_KM * lam,
    "footprint_area_km2": area,
    "earth_fraction": earth_frac,
    "check_area_numeric_km2": float(area_num),
    "check_rel_diff": abs(area - area_num) / area,
}

# ---------------------------------------------------------------- H3 Doppler
# closed form: max range-rate seen from a point on the ground track at the horizon,
# non-rotating Earth, circular orbit: v * Re / (Re + h)
rr_max = V_KM_S * RE_KM / (RE_KM + H_KM)
dop_ais = EXT["ais_f_hz"] * rr_max * 1e3 / C
dop_adsb = EXT["adsb_f_hz"] * rr_max * 1e3 / C
# Check: numerical overhead pass, finite-difference range rate
t = np.linspace(-900.0, 900.0, 180001)
w = V_KM_S / (RE_KM + H_KM)
sat = np.stack([(RE_KM + H_KM) * np.sin(w * t), (RE_KM + H_KM) * np.cos(w * t)])
gs = np.array([[0.0], [RE_KM]])
rng = np.linalg.norm(sat - gs, axis=0)
elev = np.degrees(np.arcsin(((sat - gs) * gs).sum(axis=0) / (rng * RE_KM)))
rdot = np.gradient(rng, t)
vis = elev >= 0.0
rr_num = float(np.max(np.abs(rdot[vis])))
results["H3"] = {
    "v_orbit_km_s": V_KM_S, "a_km": A_KM,
    "max_range_rate_km_s": rr_max,
    "doppler_ais_hz": dop_ais, "doppler_adsb_hz": dop_adsb,
    "doppler_ais_frac_of_channel": 2 * dop_ais / EXT["ais_bw_hz"],
    "check_numeric_range_rate_km_s": rr_num,
    "check_rel_diff": abs(rr_num - rr_max) / rr_max,
}

# ---------------------------------------------------------------- H4 ADS-B what-if
# Report ITU-R M.2413: 11 dBi, 400 K, 2.6 MHz -> N = -108.4 dBm; C/N 25.7 dB at 500 km, 16.2 dB at 1500 km
n_2413 = K_DB + 10 * math.log10(400.0) + 10 * math.log10(2.6e6) + 30
eirp_implied = n_2413 + 25.7 - 11.0 + fspl_db(EXT["adsb_f_hz"], 500e3)
cn_1500_model = eirp_implied + 11.0 - fspl_db(EXT["adsb_f_hz"], 1500e3) - n_2413
cn_eosat_nadir = eirp_implied + EXT["sc_adsb_gain_dbi"] - fspl_db(EXT["adsb_f_hz"], H_KM * 1e3) - n_2413
# largest slant range with C/N >= 9 dB (M.2413 required C/(N+I)), constant gain
d_max_km = H_KM * 10 ** ((cn_eosat_nadir - 9.0) / 20)
# elevation at that range: law of cosines
cos_nadir_angle = ((RE_KM + H_KM) ** 2 + d_max_km ** 2 - RE_KM ** 2) / (2 * (RE_KM + H_KM) * d_max_km)
eta = math.acos(cos_nadir_angle)
elev_min = math.degrees(math.acos(min(1.0, (RE_KM + H_KM) * math.sin(eta) / RE_KM)))
lam_adsb = math.radians(90.0 - elev_min) - eta
results["H4"] = {
    "noise_m2413_dbm": n_2413,
    "implied_aircraft_eirp_dbm": eirp_implied,
    "check_cn_1500km_model_db": cn_1500_model, "check_cn_1500km_published_db": 16.2,
    "cn_eosat_nadir_3dbi_db": cn_eosat_nadir,
    "max_slant_range_cn9_km": d_max_km,
    "min_elevation_deg": elev_min,
    "usable_ground_radius_km": RE_KM * lam_adsb,
}

# ---------------------------------------------------------------- H5 data volume
pass_s = PASS_MEAN_MIN * 60.0
cap_low_mb = PASSES_PER_DAY * pass_s * tiers["LOW"] / 8 / 1e6
cap_high_mb = PASSES_PER_DAY * pass_s * tiers["HIGH"] / 8 / 1e6
ais_mb_day = EXT["msgs_per_day"] * EXT["msg_bytes"] / 1e6
iq_mb_orbit = EXT["iq_bytes_s"] * 86400.0 / N_REV_DAY / 1e6
# Check: per-pass route (bits per pass x passes) and storage fill time
per_pass_high_mb = pass_s * tiers["HIGH"] / 8 / 1e6
results["H5"] = {
    "passes_per_day": PASSES_PER_DAY, "pass_mean_s": pass_s,
    "capacity_low_mb_day": cap_low_mb, "capacity_high_mb_day": cap_high_mb,
    "ais_decoded_mb_day": ais_mb_day,
    "ais_frac_of_low": ais_mb_day / cap_low_mb, "ais_frac_of_high": ais_mb_day / cap_high_mb,
    "iq_snapshot_mb_per_orbit": iq_mb_orbit,
    "iq_orbits_to_fill_store": STORE_MB / iq_mb_orbit,
    "check_per_pass_high_x_passes_mb": per_pass_high_mb * PASSES_PER_DAY,
    "note": "capacity excludes RS/frame overhead (1115-byte frame, RS(255,223)) and ignores overlapping passes",
}

# ---------------------------------------------------------------- H6 power
new_margin = MARGIN_W - EXT["ais_payload_w"]
new_ratio = GEN_W / (LOAD_W + EXT["ais_payload_w"])
results["H6"] = {
    "gen_w": GEN_W, "load_w": LOAD_W, "margin_w": MARGIN_W,
    "ais_payload_w": EXT["ais_payload_w"],
    "margin_with_ais_w": new_margin, "margin_ratio_with_ais": new_ratio,
    "check_energy_per_orbit_wh": EXT["ais_payload_w"] * 1440.0 / N_REV_DAY / 60.0,
    "check_ratio_from_margin": (LOAD_W + EXT["ais_payload_w"] + new_margin) / (LOAD_W + EXT["ais_payload_w"]),
}

# ---------------------------------------------------------------- S1 (supporting) FOV clearance of E2
geom = load_yaml("geometry.yaml")
MONOPOLES = {   # EXT E2: root position (m, body frame), unit direction, length lambda/4
    "vhf_mono_x": (np.array([0.05, 0.0, -0.15]), np.array([1.0, 0.0, 0.0])),
    "vhf_mono_z": (np.array([-0.04, 0.09, 0.183]), np.array([0.0, 0.0, 1.0])),
}
L_MONO = C / EXT["ais_f_hz"] / 4.0
sensors = [(s["id"], np.array(s["position_m"]), np.array(s["boresight"]), s["fov_deg"] / 2.0)
           for s in geom["star_trackers"]]
sensors.append(("imager", np.array(geom["payload"]["position_m"]),
                np.array(geom["payload"]["boresight"]), geom["payload"]["fov_deg"] / 2.0))
clear = {}
for mid, (root, u) in MONOPOLES.items():
    pts = root[None, :] + np.linspace(0.0, L_MONO, 400)[:, None] * u[None, :]
    for sid, pos, bs, half in sensors:
        v = pts - pos
        nv = np.linalg.norm(v, axis=1)
        cosang = (v @ (bs / np.linalg.norm(bs))) / nv
        ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
        clear[f"{mid}_vs_{sid}_min_deg"] = float(ang.min())
        clear[f"{mid}_vs_{sid}_half_fov_deg"] = float(half)
results["S1"] = {"monopole_length_m": L_MONO, **clear}

results["_inputs"] = {
    "altitude_km": H_KM, "earth_radius_km": RE_KM, "mean_motion_rev_day": N_REV_DAY,
    "tiers_bps": tiers, "store_mb": STORE_MB,
    "uhf_beacon_mhz": ttc["beacon"]["dl_freq_mhz"],
    "payload_power_w": eps["payload_power_w"],
    "ext": EXT,
}

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(results, indent=2, default=float))
    else:
        for key, block in results.items():
            if key.startswith("_"):
                continue
            print(f"== {key}")
            for k, v in block.items():
                print(f"   {k:34s} {v:.4g}" if isinstance(v, float) else f"   {k:34s} {v}")
