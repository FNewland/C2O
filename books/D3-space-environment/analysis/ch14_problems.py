#!/usr/bin/env python3
"""D3 Chapter 14 problem answers and text-support values (writes ch14_problems.out.json)."""
import json, math
import ch13_orbitlib as L
import ch14_lifetime as LT

lt = json.loads((L.HERE / "ch14_lifetime.out.json").read_text())
dp = json.loads((L.HERE / "ch14_disposal.out.json").read_text())
st = json.loads((L.HERE / "ch14_storm_drag.out.json").read_text())
out = {}
out["P14_1_dadt_F140_km_yr"] = lt["dadt_F140_km_per_yr"]
for B in (50.0, 120.0):
    out[f"P14_2_life_B{int(B)}_F140"] = LT.decay_circular(LT.H_MEAN, B, LT.const(140.0))[0]
out["P14_3_dv_F200"] = lt["dv_per_yr_F200_B77p9"]
out["P14_4_hp_5yr_F70"] = dp["hp_for_5yr_F70_km"]
out["P14_4_dv"] = dp["dv_for_5yr_F70_m_s"]
out["P14_5_ds_B77p9_km"] = st["along_track_24h_B77.9_km"]
out["P14_5_ds_B21_km"] = st["along_track_24h_B21_km"]
out["P14_6_ratio"] = lt["ratio_msis21_over_msise00_F140"]
out["P14_7_weak26_yr"] = dp["disp_2028-08_weak26_yr"]
out["P14_8_B21_forecast_yr"] = lt["life_fc_pred_h505p8_B21"]
# text support
out["T14_life_ratio_513_over_505p8_F140"] = lt["life_F140_h513_B77p9"] / lt["life_F140_h505p8_B77p9"]
out["T14_dv2yr_F140"] = 2 * lt["dv_per_yr_F140_B77p9"]
out["T14_dv2yr_F200"] = 2 * lt["dv_per_yr_F200_B77p9"]
out["T14_dv2yr_F140_B21"] = 2 * lt["dv_per_yr_F140_B21"]
out["T14_closed_form_err_pct"] = 100 * (lt["closed_form_F140_yr"] / lt["life_F140_h505p8_B77p9"] - 1)
out["T14_density_F200_over_F70_505p8"] = lt["rho_gm_200_at_505p8"] / lt["rho_gm_70_at_505p8"]
L.write_json(out, L.HERE / "ch14_problems.out.json")
for k, v in out.items():
    print(k, v)

from datetime import timedelta
fs, _ = LT.build_forecast()
v = 7685.27
dv_gm = 0.0; dv_tr = 0.0
ratio = lt["rho_track_F140"] / lt["rho_gm_140_at_505p8"]
for k in range(24):
    f = fs(LT.EPOCH + timedelta(days=30.44 * k + 15))
    rho = LT.rho_msis(LT.H_MEAN, f)
    dv_gm += rho * v ** 2 / (2 * LT.B_CFG) * 30.44 * 86400
fs_hi, _ = LT.build_forecast("high75_f10.7")
dv_hi = sum(LT.rho_msis(LT.H_MEAN, fs_hi(LT.EPOCH + timedelta(days=30.44 * k + 15))) * v ** 2 / (2 * LT.B_CFG) * 30.44 * 86400 for k in range(24))
out["T14_dv_active_forecast_globalmean"] = dv_gm
out["T14_dv_active_forecast_high75_globalmean"] = dv_hi
out["T14_track_over_globalmean_F140"] = ratio
out["T14_dv_active_forecast_B21"] = dv_gm * LT.B_CFG / LT.B_S5
L.write_json(out, L.HERE / "ch14_problems.out.json")
for k in ("T14_dv_active_forecast_globalmean", "T14_dv_active_forecast_high75_globalmean", "T14_track_over_globalmean_F140", "T14_dv_active_forecast_B21"):
    print(k, out[k])

# orbit-average density on EOSAT-1's LTAN-fixed geometry for four seasons vs global mean (F140, Ap 15)
import numpy as np, pymsis
from datetime import datetime, timezone
trk = L.track(hours=94.49 / 60.0, step_s=60.0)
t0 = trk[0]["t"]
lst = [((s["t"] - t0).total_seconds() / 3600.0 + t0.hour + t0.minute / 60 + s["lon"] / 15.0) % 24 for s in trk]
lats = np.array([s["lat"] for s in trk]); alts = np.array([s["h"] for s in trk])
ratios = {}
for d in ("2026-03-20", "2026-06-21", "2026-09-22", "2026-12-21"):
    base = datetime.fromisoformat(d + "T12:00:00+00:00")
    dates, lons = [], []
    for j, s in enumerate(trk):
        tj = base + (s["t"] - t0)
        ut = tj.hour + tj.minute / 60
        lons.append(((lst[j] - ut) * 15 + 180) % 360 - 180)
        dates.append(np.datetime64(tj.replace(tzinfo=None), "s"))
    o = pymsis.calculate(np.array(dates), np.array(lons), lats, alts, f107s=np.full(len(dates), 140.0),
                         f107as=np.full(len(dates), 140.0), aps=np.full((len(dates), 7), 15.0), version=2.1)
    ratios[d] = float(np.mean(np.squeeze(o[..., pymsis.Variable.MASS_DENSITY]))) / LT.rho_msis(LT.H_MEAN, 140.0)
out["T14_ltan_orbit_over_globalmean_F140"] = ratios
out["T14_ltan_orbit_over_globalmean_F140_mean"] = float(np.mean(list(ratios.values())))
L.write_json(out, L.HERE / "ch14_problems.out.json")
print(ratios, out["T14_ltan_orbit_over_globalmean_F140_mean"])

# ECSS high fixed case F10.7 = 250 (finding D3-DR-01 sensitivity): lifetime and make-up dV, 505.8 km, global mean
out["T14_life_F250_h505p8_B77p9"] = LT.decay_circular(LT.H_MEAN, LT.B_CFG, LT.const(250.0))[0]
rho250 = LT.rho_msis(LT.H_MEAN, 250.0)
out["T14_rho_gm_250_505p8"] = rho250
out["T14_dv_per_yr_F250_globalmean"] = rho250 * v ** 2 / (2 * LT.B_CFG) * L.YEAR_S
out["T14_dv_per_yr_F200_globalmean"] = LT.rho_msis(LT.H_MEAN, 200.0) * v ** 2 / (2 * LT.B_CFG) * L.YEAR_S
L.write_json(out, L.HERE / "ch14_problems.out.json")
for k in ("T14_life_F250_h505p8_B77p9", "T14_rho_gm_250_505p8", "T14_dv_per_yr_F250_globalmean", "T14_dv_per_yr_F200_globalmean"):
    print(k, out[k])
