#!/usr/bin/env python3
"""S8 baseline check: the headline numbers volume S8 rests on.

Loads the EOSAT-1 RF configuration (read-only) from sim/configs/eosat1/ and
computes, independently of the simulator code:

  N1  slant range and free-space path loss at the 5 deg mask (S-band down/up, UHF)
  N2  S-band downlink margin per rung and station at 5 deg (worst case and LOW)
  N3  S-band uplink: spacecraft G/T and telecommand margin at 5 deg
  N4  UHF beacon downlink margin at 5 deg
  N5  frequency plan: coherent 240/221 turnaround and maximum Doppler
  N6  antenna sizing: UHF quarter-wave element, S-band patch, hemispherical gain bound

plus two supporting numbers (occupied bandwidth per rung, PA efficiency and
dissipation). Each number is followed by an independent check.

Run from anywhere:  python3 analysis/00_baseline_check.py [--json out.json]
Only stdlib + PyYAML (+ math). No simulator code is imported, on purpose: the
point is a second route to the numbers the simulator flies.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]                     # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"

C = 299_792_458.0                          # m/s
K_DB = -228.6                              # 10 log10(k), dBW/(K Hz)
MU = 3.986004418e14                        # m^3/s^2 (WGS-84 GM)


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def db(x: float) -> float:
    return 10.0 * math.log10(x)


def slant_range_km(elev_deg: float, h_km: float, re_km: float) -> float:
    """Spherical-Earth slant range from a station at elevation elev_deg."""
    e = math.radians(elev_deg)
    r = re_km + h_km
    return math.sqrt(r**2 - (re_km * math.cos(e))**2) - re_km * math.sin(e)


def fspl_db(d_km: float, f_hz: float) -> float:
    """20 log10(4 pi d / lambda)."""
    return 20.0 * math.log10(4.0 * math.pi * d_km * 1e3 * f_hz / C)


def fspl_db_handbook(d_km: float, f_mhz: float) -> float:
    """Second route: 32.45 + 20 log f[MHz] + 20 log d[km] (ITU/handbook form)."""
    return 32.45 + 20 * math.log10(f_mhz) + 20 * math.log10(d_km)


def atm_loss(zenith_db: float, elev_deg: float) -> float:
    """Model used by EOSAT-1: zenith figure above 30 deg, cosec-scaled below."""
    if elev_deg >= 30.0:
        return zenith_db
    return zenith_db * math.sin(math.radians(30.0)) / math.sin(math.radians(elev_deg))


def gt_derate(ttc: dict, elev_deg: float) -> float:
    if elev_deg < 10.0:
        return ttc["gt_derate_below_10deg_db"]
    if elev_deg < 30.0:
        return ttc["gt_derate_below_30deg_db"]
    return 0.0


def ber_bpsk(ebn0_db: float) -> float:
    return 0.5 * math.erfc(math.sqrt(10 ** (ebn0_db / 10.0)))


def main() -> dict:
    ttc = load("subsystems/ttc.yaml")
    orbit = load("orbit.yaml")
    gs = load("planning/ground_stations.yaml")["ground_stations"]
    rfsim = load("rfsim.yaml")
    eps = load("subsystems/eps.yaml")
    geom = load("geometry.yaml")

    h = float(orbit["altitude_km"])
    re = float(orbit["earth_radius_km"])
    f_dl = ttc["dl_freq_mhz"] * 1e6
    f_ul = ttc["ul_freq_mhz"] * 1e6
    b = ttc["beacon"]
    f_bc = b["dl_freq_mhz"] * 1e6
    el = 5.0
    out: dict = {"inputs": {"altitude_km": h, "earth_radius_km": re,
                            "dl_mhz": ttc["dl_freq_mhz"], "ul_mhz": ttc["ul_freq_mhz"],
                            "beacon_mhz": b["dl_freq_mhz"]}}

    # ── N1 geometry and path loss ────────────────────────────────────────
    d5 = slant_range_km(el, h, re)
    d5_wgs = slant_range_km(el, h, 6378.137)
    n1 = {
        "slant_range_5deg_km": d5,
        "slant_range_5deg_km_Re6378": d5_wgs,
        "slant_range_90deg_km": slant_range_km(90.0, h, re),
        "fspl_dl_5deg_db": fspl_db(d5, f_dl),
        "fspl_ul_5deg_db": fspl_db(d5, f_ul),
        "fspl_beacon_5deg_db": fspl_db(d5, f_bc),
        "fspl_dl_zenith_db": fspl_db(h, f_dl),
        "check_fspl_handbook_dl_5deg_db": fspl_db_handbook(d5, ttc["dl_freq_mhz"]),
        "check_zenith_range_equals_h": abs(slant_range_km(90.0, h, re) - h) < 1e-9,
        "check_horizon_range_km": slant_range_km(0.0, h, re),
        "check_horizon_closed_form_km": math.sqrt((re + h) ** 2 - re ** 2),
    }
    out["N1"] = n1

    # ── N2 downlink margins ──────────────────────────────────────────────
    eirp = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]           # dBW, NOMINAL PA (2 W)
    losses = atm_loss(ttc["atmospheric_loss_db"], el) + ttc["polarization_loss_db"] \
        + ttc["implementation_loss_db"]
    rows = {}
    for st in gs:
        gt = st["g_t_db"] - gt_derate(ttc, el)
        cn0 = eirp - fspl_db(d5, f_dl) - losses + gt - K_DB
        rows[st["name"]] = {}
        for tier in ttc["tm_rate_tiers"]:
            ebn0 = cn0 - db(tier["bps"])
            req = ttc["required_eb_n0_db"] - tier["coding_gain_db"]
            # second route: required C/N0 = req Eb/N0 + 10log R, margin = C/N0 - that
            margin_cn0_route = cn0 - (req + db(tier["bps"]))
            rows[st["name"]][tier["name"]] = {
                "cn0_dbhz": cn0, "ebn0_db": ebn0, "req_db": req,
                "margin_db": ebn0 - req, "check_margin_cn0_route_db": margin_cn0_route}
    worst = min(((s, t, v["margin_db"]) for s, r in rows.items() for t, v in r.items()),
                key=lambda x: x[2])
    out["N2"] = {
        "eirp_dbw": eirp,
        "losses_5deg_db": losses,
        "margins_5deg": rows,
        "worst": {"station": worst[0], "tier": worst[1], "margin_db": worst[2]},
        "low_iqaluit_db": rows["Iqaluit"]["LOW"]["margin_db"],
        "check_manual_05_table": {"HIGH_Troll": 26.0, "LOW_Iqaluit": 38.0,
                                  "SAFE_Iqaluit": 50.0},
        "check_required_uncoded_ebn0_gives_ber": ber_bpsk(ttc["required_eb_n0_db"]),
        "check_rung_steps_db": [db(16000 / 1000), db(128000 / 16000)],
    }

    # ── N3 uplink ────────────────────────────────────────────────────────
    # manual/05_ttc.md §3.1: ground EIRP 53 dBW, S/C T_sys 800 K, S/C antenna 3 dBi
    gs_eirp_manual = 53.0
    tsys_sc = 800.0
    gt_sc = ttc["sc_gain_dbi"] - db(tsys_sc)
    cn0_ul = gs_eirp_manual - fspl_db(d5, f_ul) - losses + gt_sc - K_DB
    ebn0_ul = cn0_ul - db(ttc["tc_uplink_rate_bps"])
    # independent check: EIRP a 200 W HPA into a 9 m dish would give
    eta = 0.55   # [ASSUMPTION] aperture efficiency of a 9 m S-band dish
    g9 = db(eta * (math.pi * 9.0 * f_ul / C) ** 2)
    out["N3"] = {
        "sc_gt_dbk": gt_sc,
        "cn0_ul_dbhz": cn0_ul,
        "ebn0_ul_db": ebn0_ul,
        "margin_ul_vs_9p6_db": ebn0_ul - ttc["required_eb_n0_db"],
        "manual_claim": "> 6 dB at 5 deg",
        "rfsim_tc_uplink_ebn0_db": rfsim["pipeline"]["tc_uplink_eb_n0_db"],
        "check_9m_dish_gain_dbi_eta055": g9,
        "check_full_hpa_eirp_dbw": db(gs[0]["tx_power_w"]) + g9,
        "check_backoff_implied_by_53dbw_db": db(gs[0]["tx_power_w"]) + g9 - gs_eirp_manual,
        "check_received_power_at_sc_dbm": gs_eirp_manual - fspl_db(d5, f_ul) - losses
        + ttc["sc_gain_dbi"] + 30.0,
    }

    # ── N4 UHF beacon ────────────────────────────────────────────────────
    eirp_b = db(b["rf_power_w"]) + b["sc_gain_dbi"]
    loss_b = atm_loss(b["atmospheric_loss_db"], el) + b["polarization_loss_db"] \
        + b["implementation_loss_db"]
    req_b = b["required_eb_n0_db"] - b["coding_gain_db"]
    m_b_noderate = eirp_b - fspl_db(d5, f_bc) - loss_b + b["gs_g_t_db"] - K_DB \
        - db(b["bps"]) - req_b
    m_b_derate = m_b_noderate - gt_derate(ttc, el)
    # check: rebuild from the S-band SAFE rung at Iqaluit by differences
    safe_iq = rows["Iqaluit"]["SAFE"]["margin_db"]
    diff = (
        (eirp_b - eirp)
        + (fspl_db(d5, f_dl) - fspl_db(d5, f_bc))
        - (loss_b - losses)
        + (b["gs_g_t_db"] - gs[0]["g_t_db"])
        - (db(b["bps"]) - db(1000))
        - (req_b - (ttc["required_eb_n0_db"] - ttc["tm_rate_tiers"][0]["coding_gain_db"]))
    )
    out["N4"] = {
        "eirp_dbw": eirp_b,
        "margin_5deg_with_gt_derate_db": m_b_derate,
        "margin_5deg_without_gt_derate_db": m_b_noderate,
        "ttc_yaml_comment_claim_db": "~27",
        "check_by_differences_from_SAFE_Iqaluit_db": safe_iq + diff,
        "check_delta_fspl_db": 20 * math.log10(f_dl / f_bc),
    }

    # ── N5 frequency plan ────────────────────────────────────────────────
    v = math.sqrt(MU / ((re + h) * 1e3))                   # m/s circular
    # max range rate for an overhead pass at elevation e (non-rotating Earth):
    # rdot = v * (Re cos e)/(Re+h)
    rdot5 = v * (re * math.cos(math.radians(el))) / (re + h)
    rdot0 = v * re / (re + h)
    out["N5"] = {
        "turnaround_dl_from_ul_mhz": ttc["ul_freq_mhz"] * 240 / 221,
        "ul_for_coherent_dl_mhz": ttc["dl_freq_mhz"] * 221 / 240,
        "offset_dl_khz": (ttc["ul_freq_mhz"] * 240 / 221 - ttc["dl_freq_mhz"]) * 1e3,
        "orbital_speed_m_s": v,
        "max_range_rate_5deg_m_s": rdot5,
        "max_doppler_ul_5deg_khz": f_ul * rdot5 / C / 1e3,
        "max_doppler_dl_5deg_khz": f_dl * rdot5 / C / 1e3,
        "max_doppler_beacon_5deg_khz": f_bc * rdot5 / C / 1e3,
        "check_rdot_bounded_by_v": rdot0 < v,
        "check_period_min": 2 * math.pi * math.sqrt(((re + h) * 1e3) ** 3 / MU) / 60,
        "check_rfsim_example_max_doppler_khz_550km": 48.0,
    }

    # ── N6 antennas ──────────────────────────────────────────────────────
    lam_b = C / f_bc
    uhf = next(a for a in geom["antennas"] if a["id"] == "uhf_dipole")
    # patch on [EXTENSION] Rogers RO4003C, er 3.55, h 1.524 mm (Hammerstad/Balanis)
    er, hs = 3.55, 1.524e-3
    W = C / (2 * f_dl) * math.sqrt(2 / (er + 1))
    eeff = (er + 1) / 2 + (er - 1) / 2 * (1 + 12 * hs / W) ** -0.5
    dL = 0.412 * hs * ((eeff + 0.3) * (W / hs + 0.264)) / ((eeff - 0.258) * (W / hs + 0.8))
    L = C / (2 * f_dl * math.sqrt(eeff)) - 2 * dL
    L_air = C / (2 * f_dl)                                  # limiting case er -> 1
    out["N6"] = {
        "uhf_lambda_m": lam_b,
        "uhf_quarter_wave_m": lam_b / 4,
        "geometry_uhf_length_m": uhf["length_m"],
        "uhf_half_wave_dipole_m": lam_b / 2,
        "patch_W_mm": W * 1e3, "patch_L_mm": L * 1e3, "patch_eeff": eeff,
        "check_patch_L_air_mm_lambda_over_2": L_air * 1e3,
        "check_patch_L_over_L_air_vs_1_over_sqrt_eeff": [L / L_air, 1 / math.sqrt(eeff)],
        "hemispherical_uniform_gain_dbi": db(2.0),
        "dipole_directivity_dbi": db(1.64),
    }

    # N6b: single-patch coverage with a cos^q power pattern over a hemisphere.
    # [EXTENSION] boresight directivity 6.5 dBi (typical single S-band CubeSat patch).
    d0 = 10 ** (6.5 / 10)
    q = d0 / 2 - 1                                          # D = 2(q+1) for cos^q
    th3 = math.degrees(math.acos((10 ** (ttc["sc_gain_dbi"] / 10) / d0) ** (1 / q)))
    out["N6"]["patch_cosq_exponent"] = q
    out["N6"]["patch_angle_where_gain_falls_to_cfg_dbi_deg"] = th3
    out["N6"]["patch_gain_at_60deg_dbi"] = db(d0 * math.cos(math.radians(60)) ** q)
    out["N6"]["patch_gain_at_80deg_dbi"] = db(d0 * math.cos(math.radians(80)) ** q)
    out["N6"]["check_cosq_q0_gives_3p01_dbi"] = db(2 * (0 + 1))
    out["N6"]["splitter_two_patch_loss_db"] = db(2.0)

    # N3b: spacecraft receiver noise temperature from a noise-figure chain
    # [EXTENSION] T_ant 290 K (Earth fills ~half the hemisphere of a nadir patch),
    # feed loss 0.5 dB at 290 K, receiver NF 3.5 dB.
    t0 = 290.0
    l_feed = 10 ** (0.5 / 10)
    t_rx = t0 * (10 ** (3.5 / 10) - 1)
    t_sys = 290.0 / l_feed + t0 * (1 - 1 / l_feed) + t_rx
    out["N3"]["tsys_from_nf_chain_k"] = t_sys
    out["N3"]["tsys_check_vs_manual_800k_db"] = db(800.0) - db(t_sys)
    out["N3"]["rx_sensitivity_dbm_at_4kbps_ebn0_9p6"] = (K_DB + db(t_sys)
        + db(ttc["tc_uplink_rate_bps"]) + ttc["required_eb_n0_db"] + 30.0)

    # N7: harmonic / two-tone intermodulation hits on the on-board receivers.
    tx = {"S_TX": ttc["dl_freq_mhz"], "UHF_TX": b["dl_freq_mhz"]}
    rx = {"S_RX": ttc["ul_freq_mhz"], "GPS_L1": 1575.42, "UHF_beacon_self": None}
    hits = []
    for m in range(0, 6):
        for n in range(-5, 6):
            if m == 0 and n == 0:
                continue
            order = abs(m) + abs(n)
            if order > 5:
                continue
            f = m * tx["S_TX"] + n * tx["UHF_TX"]
            for rn, fr in (("S_RX", rx["S_RX"]), ("GPS_L1", rx["GPS_L1"])):
                if abs(abs(f) - fr) <= 15.0:
                    hits.append({"m_S": m, "n_UHF": n, "order": order,
                                 "f_mhz": abs(f), "victim": rn, "offset_mhz": abs(f) - fr})
    out["N7_harmonic_im_hits_within_15MHz"] = hits

    # ── supporting: occupied bandwidth, PA efficiency ───────────────────
    rs_exp = 255 / 223
    frame_exp = 1115 / 1107          # ttc.yaml comment's frame factor
    alpha = rfsim["pipeline"]["rrc_rolloff"]
    bw = {}
    for t in ttc["tm_rate_tiers"]:
        conv = 2.0 if t["coding"] == "CONV_RS" else 1.0
        bps_sym = 2.0 if t["modulation"] in ("QPSK", "OQPSK") else 1.0
        rs_sym = t["bps"] * rs_exp * frame_exp * conv / bps_sym
        bw[t["name"]] = {"coded_symbol_rate_sps": rs_sym, "occupied_bw_khz": rs_sym * (1 + alpha) / 1e3}
    out["supporting"] = {
        "occupied_bw": bw,
        "check_manual_bw_khz": {"SAFE": 3.1, "LOW": 49.8, "HIGH": 99.5},
        "pa_dc_to_rf_eff_nominal": ttc["pa_ref_power_w"] / eps["transponder_hi_power_w"],
        "pa_dissipation_nominal_w": eps["transponder_hi_power_w"] - ttc["pa_ref_power_w"],
        "pa_dc_to_rf_eff_max_level": ttc["pa_max_power_w"] / eps["transponder_hi_power_w"],
        "eps_comment_low_tier_rf_w": 0.5,
        "pa_dc_to_rf_eff_low_tier_eps": 0.5 / eps["transponder_power_w"],
    }
    return out


def _fmt(d, ind=0):
    pad = "  " * ind
    for k, v in d.items():
        if isinstance(v, dict):
            print(f"{pad}{k}:")
            _fmt(v, ind + 1)
        elif isinstance(v, float):
            print(f"{pad}{k}: {v:.3f}" if abs(v) >= 1e-2 or v == 0 else f"{pad}{k}: {v:.3e}")
        else:
            print(f"{pad}{k}: {v}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write results to this JSON file")
    a = ap.parse_args()
    res = main()
    _fmt(res)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
