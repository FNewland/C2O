"""S2 Chapter 15 -- seasonal trend of the panel temperatures and the signature of coating degradation.

Seasons: the two beta extremes of the year with the solar flux of that date,
S(d) = 1361 (1 + e cos(2 pi (d - 3)/365.25))^2, e = 0.0167 (perihelion about 3 January, d = day of year):
O1 NUMBER_LOG gives the worst-beta day as day 345 and the maximum-eclipse day as day 95, counted from the TLE
epoch 2026-08-20; these are 31 July 2027 (beta -31.2 deg, day of year 212) and 23 November 2026 (beta -20.8 deg,
day of year 327), matching Chapter 2's 30 July and 22 November;
albedo 0.30 and OLR 237 W/m2 held at the configured nominal values; nominal loads (cooler off).
Degradation: the Z-93 white areas' solar absorptance raised by d_alpha (face alpha rises by the white
fraction x d_alpha); sensitivity dT/d(d_alpha) by a +0.02 step, reported per 0.01.
Detection: with 60 s samples and sensor sigma 0.25 K (X5), a monthly orbit-average has negligible
random error; the limit is how well the model removes the season. The script reports the seasonal
change of each panel's orbit-average and the degradation step that equals 10 % of it.
Output ch15_trends.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch13_netlib as nl

HERE = Path(__file__).resolve().parent
net = nl.load_network()
FACES = ["panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz", "payload", "battery", "structure"]
WHITE = {}
for s in nl.TCS["network"]["surfaces"]:
    if "normal" in s:
        WHITE[s["node"]] = sum(c["fraction"] for c in s["coatings"] if abs(c["alpha"] - 0.17) < 1e-9)


def S_of(day):
    return 1361.0 * (1 + 0.0167 * math.cos(2 * math.pi * (day - 3) / 365.25)) ** 2


def mean_T(beta, S, dalpha=0.0):
    env = (S, 0.30, 237.0)
    add = {n: f * dalpha for n, f in WHITE.items()}
    q, ea, _ = nl.env_loads(net, beta, env, alpha_add=add)
    P = np.tile(nl.case_power(net, "nominal"), (q.shape[0], 1))
    r = nl.transient(net, q, ea, P, n_orbits=14, heaters=[nl.HEATERS["battery"], nl.HEATERS["obc"]],
                     T_init=285.0)
    return {n: float(r["T"][:, net.idx[n]].mean() - nl.K0) for n in FACES}


import datetime as _dt
EPOCH = _dt.date(2026, 8, 20)
D_HOT, D_COLD = EPOCH + _dt.timedelta(days=345), EPOCH + _dt.timedelta(days=95)
seas = {"day345": {"beta": -31.2, "S": S_of(D_HOT.timetuple().tm_yday), "date": D_HOT.isoformat()},
        "day95": {"beta": -20.8, "S": S_of(D_COLD.timetuple().tm_yday), "date": D_COLD.isoformat()}}
for k, v in seas.items():
    v["T"] = mean_T(v["beta"], v["S"])
delta_season = {n: seas["day345"]["T"][n] - seas["day95"]["T"][n] for n in FACES}
Td = mean_T(-31.2, seas["day345"]["S"], 0.02)
sens = {n: (Td[n] - seas["day345"]["T"][n]) / 2.0 for n in FACES}     # K per 0.01
out = {"white_fraction": WHITE, "seasons": seas, "season_delta_K": delta_season,
       "sens_K_per_0p01_dalpha": sens,
       "dalpha_equal_10pct_season": {n: (0.1 * abs(delta_season[n]) / abs(sens[n]) * 0.01) if abs(sens[n]) > 1e-6
                                     else None for n in FACES}}
(HERE / "ch15_trends.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
