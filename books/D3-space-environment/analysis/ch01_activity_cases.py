"""D3 Chapter 1: solar and geomagnetic activity indices and EOSAT-1 activity cases.

Inputs (cached once in analysis/data/, downloaded 2026-12-01):
  gfz_Kp_ap_Ap_SN_F107_since_1932.txt  GFZ Potsdam (CC BY 4.0; SN from WDC-SILSO, CC BY-NC 4.0;
                                       F10.7 from DRAO/NRCan)  [GFZ-KP]
  nrcan_fluxtable.txt                  NRCan Penticton F10.7 table  [NRCAN-F107]
  swpc_predicted_solar_cycle.json      NOAA SWPC updated Cycle 25 prediction  [SWPC-CYCLE]
  swpc_observed_solar_cycle_indices.json
  sim/configs/eosat1/orbit.yaml (t0_epoch), subsystems/prop.yaml (design F10.7 ~150, 2-yr phase),
  subsystems/eps.yaml (design_life_years 3.0)

Run: python3 analysis/ch01_activity_cases.py   -> analysis/ch01_activity_cases.out.json
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ch01_04_common import HERE, DATA, load_gfz, load_swpc_pred, write_json  # noqa: E402

EPOCH = datetime(2026, 8, 20, tzinfo=timezone.utc)
ECC = 0.01671         # Earth orbit eccentricity (for the 1 AU adjustment check)
S0 = 1361.0           # W/m^2, sim/configs/eosat1/simulation.yaml; Kopp & Lean (2011) 1360.8


def centred_mean(x, i, half=40):
    w = x[i - half:i + half + 1]
    w = w[w > 0]
    return float(w.mean()), int(len(w))


def monthly(g, key):
    ym = g["year"] * 12 + (g["month"] - 1)
    out = {}
    for k in np.unique(ym):
        v = g[key][ym == k]
        v = v[v >= 0]
        if len(v):
            out[int(k)] = float(v.mean())
    return out


def smooth13(keys, vals):
    """Standard 13-month running mean with half weight on the end months."""
    w = np.array([0.5] + [1.0] * 11 + [0.5]) / 12.0
    sm = np.full(len(vals), np.nan)
    for i in range(6, len(vals) - 6):
        sm[i] = np.dot(w, vals[i - 6:i + 7])
    return sm


def main():
    g = load_gfz()
    dates = g["date"]
    idx = {d.date(): i for i, d in enumerate(dates)}
    R = {}

    # --- 1. Epoch values and 81-day centred means
    i0 = idx[EPOCH.date()]
    R["epoch_F107obs_daily"] = float(g["F107obs"][i0])
    R["epoch_F107adj_daily"] = float(g["F107adj"][i0])
    R["epoch_F107obs_81d"], R["epoch_81d_n"] = centred_mean(g["F107obs"], i0)
    R["epoch_F107adj_81d"], _ = centred_mean(g["F107adj"], i0)
    R["epoch_Ap"] = float(g["Ap"][i0])
    R["epoch_SN"] = float(g["SN"][i0])
    # NRCan cross-check (local-noon 20:00 UT value)
    nr = {}
    for ln in (DATA / "nrcan_fluxtable.txt").read_text().splitlines()[2:]:
        p = ln.split()
        if len(p) >= 6 and p[1].startswith("20"):
            nr[p[0]] = float(p[4])
    R["nrcan_F107obs_epoch"] = nr.get(EPOCH.strftime("%Y%m%d"))

    # --- 2. obs/adj ratio (1 AU adjustment)
    ok = (g["F107obs"] > 0) & (g["F107adj"] > 0)
    ratio = g["F107obs"][ok] / g["F107adj"][ok]
    R["obs_adj_ratio_p01"] = float(np.percentile(ratio, 1))
    R["obs_adj_ratio_p99"] = float(np.percentile(ratio, 99))
    R["obs_adj_ratio_theory_min"] = 1 / (1 + ECC) ** 2
    R["obs_adj_ratio_theory_max"] = 1 / (1 - ECC) ** 2
    R["S_perihelion"] = S0 / (1 - ECC) ** 2
    R["S_aphelion"] = S0 / (1 + ECC) ** 2

    # --- 3. monthly series, Cycle 24 SN-F10.7 fit
    mSN, mF = monthly(g, "SN"), monthly(g, "F107adj")
    keys = sorted(set(mSN) & set(mF))
    k0, k1 = 2008 * 12 + 11, 2019 * 12 + 11    # Dec 2008 .. Dec 2019
    xs = np.array([mSN[k] for k in keys if k0 <= k <= k1])
    ys = np.array([mF[k] for k in keys if k0 <= k <= k1])
    b, a = np.polyfit(xs, ys, 1)
    R["c24_fit_slope"], R["c24_fit_intercept"] = float(b), float(a)
    R["c24_fit_r"] = float(np.corrcoef(xs, ys)[0, 1])
    R["c24_fit_n_months"] = int(len(xs))
    R["c24_fit_rms_sfu"] = float(np.sqrt(np.mean((ys - (a + b * xs)) ** 2)))

    # --- 4. Cycle statistics from 13-month smoothed SN (cycles 17-25)
    kk = np.array(sorted(mSN))
    vv = np.array([mSN[k] for k in kk])
    sm = smooth13(kk, vv)
    approx_min = [1933.7, 1944.1, 1954.3, 1964.8, 1976.2, 1986.7, 1996.4, 2008.9, 2019.9]
    yrs = kk / 12.0 + 1 / 24.0
    mins = []
    for am in approx_min:
        sel = (np.abs(yrs - am) < 1.5) & np.isfinite(sm)
        j = np.where(sel)[0][np.argmin(sm[sel])]
        mins.append((float(yrs[j]), float(sm[j])))
    cycles = []
    for c, (m0, m1) in enumerate(zip(mins, mins[1:] + [None]), start=17):
        lo = m0[0]
        hi = m1[0] if m1 else yrs[np.isfinite(sm)][-1] + 1e-6
        sel = (yrs >= lo) & (yrs < hi) & np.isfinite(sm)
        j = np.where(sel)[0][np.argmax(sm[sel])]
        cycles.append({"cycle": c, "min_year": round(m0[0], 2), "min_sm": round(m0[1], 1),
                       "max_year": round(float(yrs[j]), 2), "max_sm": round(float(sm[j]), 1),
                       "rise_yr": round(float(yrs[j]) - m0[0], 2),
                       "length_yr": round(m1[0] - m0[0], 2) if m1 else None})
    R["cycles"] = cycles
    amps = np.array([c["max_sm"] for c in cycles[:-1]])
    lens = np.array([c["length_yr"] for c in cycles[:-1]])
    R["cycles17_24_amp_mean"], R["cycles17_24_amp_sd"] = float(amps.mean()), float(amps.std(ddof=1))
    R["cycles17_24_len_mean"], R["cycles17_24_len_sd"] = float(lens.mean()), float(lens.std(ddof=1))
    R["cycles17_24_len_min"], R["cycles17_24_len_max"] = float(lens.min()), float(lens.max())
    R["last_smoothed_month"] = float(yrs[np.isfinite(sm)][-1])
    # independent check: ECSS-E-ST-10-04C Rev.1 Table B-2 (years of min, max; cycle length)
    b2 = {17: (1933.8, 1937.4, 10.4), 18: (1944.2, 1947.5, 10.1), 19: (1954.3, 1957.9, 10.6),
          20: (1964.9, 1968.9, 11.6), 21: (1976.5, 1979.9, 10.3), 22: (1986.8, 1989.6, 9.7),
          23: (1996.4, 2001.9, 12.5), 24: (2008.9, 2014.3, None)}
    dmin = [abs(c["min_year"] - b2[c["cycle"]][0]) for c in cycles if c["cycle"] in b2]
    dmax = [abs(c["max_year"] - b2[c["cycle"]][1]) for c in cycles if c["cycle"] in b2]
    dlen = [abs(c["length_yr"] - b2[c["cycle"]][2]) for c in cycles if c["cycle"] in b2 and b2[c["cycle"]][2]]
    R["check_ecss_B2_max_dmin_yr"] = float(max(dmin))
    R["check_ecss_B2_median_dmax_yr"] = float(np.median(dmax))
    R["check_ecss_B2_max_dmax_yr"] = float(max(dmax))
    R["check_ecss_B2_max_dlen_yr"] = float(max(dlen))
    R["ecss_B2_c24_max_sm"] = 116.4
    # ECSS eq. 6-2 (F10.7 = 63.7 + 0.728 R + 8.9e-4 R^2) against Cycle 24 monthly data with SN v2
    pred62 = 63.7 + 0.728 * xs + 8.9e-4 * xs ** 2
    R["ecss_eq62_bias_sfu_c24"] = float(np.mean(pred62 - ys))
    R["ecss_eq62_rms_sfu_c24"] = float(np.sqrt(np.mean((pred62 - ys) ** 2)))
    R["ecss_eq62_at_SN100"] = 63.7 + 72.8 + 8.9
    R["fit_at_SN100"] = float(a + b * 100)
    # ECSS-E-ST-10-04 Table 6-3 fixed values (long-term low/moderate/high; short-term)
    R["ecss_T63_longterm_F107"] = [65, 140, 250]
    R["ecss_T63_shortterm_F107"] = [65, 140, 300]
    R["ecss_T63_longterm_Ap"] = [0, 15, 45]
    R["ecss_T63_shortterm_Ap"] = [0, 15, 240]
    # ECSS Table 6-4 storm ap profile: daily mean of the eight 3-h values 3..24 h
    ap64 = [15, 15, 300, 130, 50, 15, 15, 15, 15]
    R["ecss_T64_ap_mean_8"] = float(np.mean(ap64[1:]))
    # SEP-model active period: peak -2.5 yr to +4.5 yr (SPENVIS model convention)
    c25 = cycles[-1]
    R["c25_active_start"] = c25["max_year"] - 2.5
    R["c25_active_end"] = c25["max_year"] + 4.5

    # --- 5. Kp distribution 1957-2025
    sel = np.array([(1957 <= d.year <= 2025) for d in dates])
    kp = g["kp"][sel].ravel()
    kp = kp[kp >= 0]
    cls = np.rint(kp).astype(int)
    R["kp_n_intervals"] = int(len(kp))
    R["kp_pct_by_class"] = {int(c): float(100 * np.mean(cls == c)) for c in range(10)}
    for th in (5, 6, 7, 8, 9):
        R[f"kp_pct_ge{th}"] = float(100 * np.mean(kp >= th - 1 / 3 - 1e-6))
        R[f"kp_intervals_per_yr_ge{th}"] = float(np.sum(kp >= th - 1 / 3 - 1e-6) / 69.0)
    # G-scale by Kp: G1 = 5, ... (SWPC uses Kp 5- and above? use Kp >= 5- i.e. 4.667)
    R["kp_median"] = float(np.median(kp))

    # --- 6. Days with Ap >= 50, Cycle 24 vs Cycle 25 to date
    def count_ap(d0, d1, th=50):
        s = np.array([(d0 <= d < d1) for d in dates])
        return int(np.sum(g["Ap"][s] >= th)), int(np.sum(s))
    R["c24_days_Ap_ge50"], R["c24_days"] = count_ap(datetime(2008, 12, 1, tzinfo=timezone.utc),
                                                    datetime(2019, 12, 1, tzinfo=timezone.utc))
    R["c25_days_Ap_ge50"], R["c25_days"] = count_ap(datetime(2019, 12, 1, tzinfo=timezone.utc),
                                                    datetime(2026, 12, 1, tzinfo=timezone.utc))
    # --- 7. Largest Ap days in Cycle 25
    s25 = np.where([d >= datetime(2019, 12, 1, tzinfo=timezone.utc) for d in dates])[0]
    top = s25[np.argsort(g["Ap"][s25])[::-1][:5]]
    R["c25_top_Ap"] = [{"date": dates[j].date().isoformat(), "Ap": float(g["Ap"][j]),
                        "Kp_max": float(g["kp"][j].max())} for j in top]
    R["record_Ap_since_1932"] = {"date": dates[int(np.argmax(g["Ap"]))].date().isoformat(),
                                 "Ap": float(g["Ap"].max())}
    # daily F10.7 statistics in Cycle 25 to date, 81-day means
    f25 = g["F107obs"][s25]
    R["c25_F107obs_daily_max"] = float(f25.max())
    R["c25_pct_days_F107_gt200"] = float(100 * np.mean(f25 > 200))
    R["c25_pct_days_F107_lt70"] = float(100 * np.mean(f25[f25 > 0] < 70))
    f81 = np.array([centred_mean(g["F107obs"], j)[0] for j in s25 if j + 40 < len(dates)])
    R["c25_F107obs_81d_max"] = float(f81.max())
    R["c25_F107obs_81d_min"] = float(f81.min())
    all81 = np.array([centred_mean(g["F107obs"], j)[0]
                      for j in range(len(dates)) if dates[j].year >= 1957 and j + 40 < len(dates)])
    R["since1957_F107obs_81d_min"] = float(all81.min())
    R["since1957_F107obs_81d_max"] = float(all81.max())
    R["since1957_pct_81d_gt200"] = float(100 * np.mean(all81 > 200))
    R["since1957_pct_81d_lt70"] = float(100 * np.mean(all81 < 70))

    # --- 8. Observed Aug-Nov 2026 vs predicted
    pred = {p["time-tag"]: p for p in load_swpc_pred()}
    obs_m = {}
    for ym in ("2026-08", "2026-09", "2026-10", "2026-11"):
        y, m = map(int, ym.split("-"))
        k = y * 12 + m - 1
        fobs = monthly(g, "F107obs")
        obs_m[ym] = {"obs": round(fobs[k], 1), "pred": pred[ym]["predicted_f10.7"],
                     "lo75": pred[ym]["low75_f10.7"], "hi75": pred[ym]["high75_f10.7"]}
    R["obs_vs_pred_2026"] = obs_m

    # --- 9. SWPC prediction over the active phase, design life, and a 2-yr slip
    tags = sorted(pred)
    R["pred_first"], R["pred_last"] = tags[0], tags[-1]

    def window(t0, t1):
        sel = [t for t in tags if t0 <= t <= t1]
        P = np.array([pred[t]["predicted_f10.7"] for t in sel])
        lo = np.array([pred[t]["low75_f10.7"] for t in sel])
        hi = np.array([pred[t]["high75_f10.7"] for t in sel])
        # 81-day (3-month centred) mean of the monthly prediction
        P3 = np.convolve(P, np.ones(3) / 3, mode="valid")
        return {"from": sel[0], "to": sel[-1], "n": len(sel),
                "mean": float(P.mean()), "first": float(P[0]), "last": float(P[-1]),
                "max": float(P.max()), "min": float(P.min()),
                "hi75_max": float(hi.max()), "lo75_min": float(lo.min()),
                "hi75_mean": float(hi.mean()), "lo75_mean": float(lo.mean()),
                "P3_max": float(P3.max()), "P3_min": float(P3.min()),
                "series": {t: pred[t]["predicted_f10.7"] for t in sel}}
    R["pred_active_2yr"] = window("2026-08", "2028-07")
    R["pred_design_3yr"] = window("2026-08", "2029-07")
    R["pred_slip_2yr"] = window("2028-08", "2030-07") if tags[-1] >= "2030-07" else window(
        "2028-08", tags[-1])
    # case check
    R["prop_design_F107"] = 150.0
    R["cases"] = [70, 140, 200]
    pa = R["pred_active_2yr"]
    R["case_check_mean_inside_band"] = bool(70 <= pa["mean"] <= 200)
    R["case_check_prop150_between_mean_high"] = bool(140 <= 150 <= 200)

    # --- same-phase check: max 81-day mean in the window (max+1.85, max+3.85) yr for cycles 19-24
    dec = np.array([d.year + (d.timetuple().tm_yday - 0.5) / 365.25 for d in dates])
    ph = {}
    for c in cycles:
        if c["cycle"] < 19 or c["cycle"] > 24:
            continue
        sel = np.where((dec >= c["max_year"] + 1.85) & (dec < c["max_year"] + 3.85))[0]
        v = [centred_mean(g["F107obs"], j)[0] for j in sel]
        ph[c["cycle"]] = {"max_sm_SN": c["max_sm"], "max_81d": float(max(v)), "mean_81d": float(np.mean(v))}
    R["same_phase_81d"] = ph
    # --- problems
    P = {}
    j = idx[datetime(2024, 5, 11, tzinfo=timezone.utc).date()]
    P["p1_F107obs_81d_2024_05_11"] = centred_mean(g["F107obs"], j)[0]
    P["p1_F107obs_daily_2024_05_11"] = float(g["F107obs"][j])
    jm = idx[datetime(2024, 5, 10, tzinfo=timezone.utc).date()]
    P["p1_F107obs_daily_2024_05_10"] = float(g["F107obs"][jm])
    P["p2_fit_at_SN_82p4"] = float(a + b * 82.4)
    P["p2_swpc_pred_F107_2026_08"] = pred["2026-08"]["predicted_f10.7"]
    s3 = [j for j, d in enumerate(dates) if datetime(2019, 12, 1, tzinfo=timezone.utc) <= d <
          datetime(2022, 12, 1, tzinfo=timezone.utc)]
    f81s = np.array([centred_mean(g["F107obs"], j)[0] for j in s3])
    P["p3_minlaunch_81d_min"], P["p3_minlaunch_81d_max"] = float(f81s.min()), float(f81s.max())
    P["p3_minlaunch_81d_mean"] = float(f81s.mean())
    P["p7_expected_kp_ge7_in_2yr"] = 2 * R["kp_intervals_per_yr_ge7"]
    P["p8_flux_change_pct"] = 100 * (R["S_perihelion"] / R["S_aphelion"] - 1)
    R["problems"] = P
    write_json(R, HERE / "ch01_activity_cases.out.json")
    for k, v in R.items():
        if k not in ("pred_active_2yr", "pred_design_3yr", "pred_slip_2yr", "cycles"):
            print(f"{k}: {v}")
    for c in cycles:
        print(c)
    for k in ("pred_active_2yr", "pred_design_3yr", "pred_slip_2yr"):
        d = dict(R[k]); d.pop("series")
        print(k, d)


if __name__ == "__main__":
    main()
