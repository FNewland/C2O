#!/usr/bin/env python3
"""D3 Chapter 14: storm-time density at EOSAT-1's orbit, May 2024 geomagnetic storm.

Run:  python3 ch14_storm_drag.py     (writes ch14_storm_drag.out.json)

Method: NRLMSIS 2.1 (pymsis) with the observed GFZ indices (CC BY 4.0, cached in
analysis/data/): daily F10.7 observed, 81-day centred mean of F10.7 observed, and the
seven-element ap history NRLMSIS expects (daily Ap; 3-h ap now, -3 h, -6 h, -9 h; mean of
the eight 3-h values from -12 to -33 h and from -36 to -57 h). Density is averaged over one
orbit of the EOSAT-1 track geometry kept at the same local solar time (LTAN about 10:00,
latitudes and altitudes from the SGP4 track of the TLE), every 3 h from 6 to 16 May 2024.

Consequence: unmodelled density excess d_rho over a time t gives an along-track error
    ds = (3/4) n (d a_dot) t^2,  d a_dot = sqrt(mu a) d_rho / B  (circular orbit),
derived in the chapter (and Appendix B); evaluated for B = 77.9 and 21 kg/m^2.
Check: dimensional (m), and a numerical double integration of the same linear model.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch14_storm_drag.out.json"
UTC = timezone.utc


def main():
    import pymsis
    rows = L.load_gfz()
    byday = {r["date"].date(): r for r in rows}
    trk = L.track(hours=94.49 / 60.0, step_s=60.0)
    t0 = trk[0]["t"]
    # local solar time of each sample at the TLE epoch (mean solar time)
    lst = [((s["t"] - t0).total_seconds() / 3600.0 + t0.hour + t0.minute / 60 + s["lon"] / 15.0) % 24
           for s in trk]
    lats = np.array([s["lat"] for s in trk]); alts = np.array([s["h"] for s in trk])

    def ap3(t):
        r = byday[t.date()]
        return r["ap"][t.hour // 3]

    def f81(day):
        vals = [byday[day + timedelta(days=k)]["f107obs"] for k in range(-40, 41)
                if (day + timedelta(days=k)) in byday and byday[day + timedelta(days=k)]["f107obs"] > 0]
        return float(np.mean(vals))

    start = datetime(2024, 5, 6, tzinfo=UTC)
    times, rho, kp, apnow = [], [], [], []
    for k in range(int(10 * 8) + 1):
        t = start + timedelta(hours=3 * k)
        # NRLMSIS uses the previous day's F10.7
        fday = byday[(t - timedelta(days=1)).date()]["f107obs"]
        fa = f81(t.date())
        aps = [byday[t.date()]["Ap"], ap3(t), ap3(t - timedelta(hours=3)), ap3(t - timedelta(hours=6)),
               ap3(t - timedelta(hours=9)),
               float(np.mean([ap3(t - timedelta(hours=h)) for h in range(12, 34, 3)])),
               float(np.mean([ap3(t - timedelta(hours=h)) for h in range(36, 58, 3)]))]
        dates, lons = [], []
        for j, s in enumerate(trk):
            tj = t + (s["t"] - t0)
            ut = tj.hour + tj.minute / 60 + tj.second / 3600
            lons.append(((lst[j] - ut) * 15.0 + 180) % 360 - 180)
            dates.append(np.datetime64(tj.replace(tzinfo=None), "s"))
        o = pymsis.calculate(np.array(dates), np.array(lons), lats, alts,
                             f107s=np.full(len(dates), fday), f107as=np.full(len(dates), fa),
                             aps=np.tile(aps, (len(dates), 1)), version=2.1)
        rho.append(float(np.mean(np.squeeze(o[..., pymsis.Variable.MASS_DENSITY]))))
        times.append(t); kp.append(byday[t.date()]["kp"][t.hour // 3]); apnow.append(aps[1])
    rho = np.array(rho)
    quiet = float(np.mean(rho[:16]))            # 6-7 May
    kpk = int(np.argmax(rho))
    out = {"event": "May 2024 storm (GFZ indices)", "quiet_rho_6_7May": quiet,
           "peak_rho": float(rho[kpk]), "peak_time": times[kpk].isoformat(),
           "peak_over_quiet": float(rho[kpk] / quiet),
           "max_kp": float(max(kp)), "max_ap3": float(max(apnow)),
           "f107_81day_mean_10May": f81(datetime(2024, 5, 10).date())}
    # 24 h mean excess starting at storm onset (10 May 15 UT, first ap >= 100 sample)
    onset = next(i for i, a in enumerate(apnow) if a >= 100)
    win = rho[onset:onset + 8]
    out["onset_time"] = times[onset].isoformat()
    out["mean_rho_24h_after_onset"] = float(win.mean())
    drho = float(win.mean() - quiet)
    out["mean_excess_24h"] = drho
    a = 6871.9e3
    mu = L.MU * 1e9
    n = math.sqrt(mu / a ** 3)
    t = 86400.0
    for B in (77.9, 21.0):
        adot = math.sqrt(mu * a) * drho / B
        ds = 0.75 * n * adot * t ** 2
        # numerical check: integrate d(lambda)/dt = -(3/2) n/a * da, da = adot * t
        tt = np.linspace(0, t, 20001)
        dlam = np.cumsum(-1.5 * n / a * adot * tt) * (tt[1] - tt[0])
        out[f"da_24h_B{B:g}_m"] = adot * t
        out[f"along_track_24h_B{B:g}_km"] = ds / 1e3
        out[f"along_track_24h_B{B:g}_numeric_km"] = float(abs(dlam[-1]) * a / 1e3)
    out["series"] = {"t": [x.isoformat() for x in times], "rho": rho.tolist(), "kp": kp, "ap": apnow}
    L.write_json(out, OUT)
    for k, v in out.items():
        if k != "series":
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
