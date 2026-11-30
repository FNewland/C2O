"""Lab 4 steps 3-6 (rebuild of the lost scripts/lab04_predict.py): SGP4 Doppler for the 4 Aug 2026 08:24 pass
(TLE epoch 26215.86 from SatNOGS observation 14697169), fitted to the burst-mean peak track of tmicrosat_wf.npz
with two free numbers (time shift, frequency offset). Requires skyfield (tested 1.55).
Waterfall: time runs down, frequency across."""
from sr3_common import *
from skyfield.api import load as skyload, EarthSatellite, wgs84
from scipy.optimize import least_squares
apply_style()
l1 = "1 68433U 26067T   26215.86354985  .00004214  00000-0  21159-3 0  9991"
l2 = "2 68433  97.4598 173.5270 0003654 249.6347 110.4494 15.17825338 19169"
ts = skyload.timescale()
sat = EarthSatellite(l1, l2, "T-MicroSat-2", ts)
station = wgs84.latlon(43.3601, -80.3127, elevation_m=265)
C, F_DOWN = 299792458.0, 401.025e6
tw = ts.utc(2026, 8, 4, 8, 15, np.arange(0, 900, 0.5))
topo = (sat - station).at(tw)
alt, az, dist = topo.altaz()
doppler = -F_DOWN * topo.frame_latlon_and_rates(station)[5].m_per_s / C
i_tca = np.argmin(dist.km)
t_pred = (np.arange(len(doppler)) - i_tca) * 0.5
print("TCA", tw[i_tca].utc_strftime("%H:%M:%S"), "rate %.1f Hz/s" % np.gradient(doppler, 0.5)[i_tca])
wf = np.load("data/recordings/waterfalls/tmicrosat_wf.npz")
strong = wf["zdb"] > 15
t_row, f_row = wf["t"][strong], wf["fpk"][strong]
burst = np.r_[0, np.cumsum(np.diff(t_row) > 0.2)]
tm = np.array([t_row[burst == k].mean() for k in range(burst.max() + 1)])
fm = np.array([f_row[burst == k].mean() for k in range(burst.max() + 1)])
nrow = np.bincount(burst)
tm, fm = tm[nrow >= 5], fm[nrow >= 5]
def model(p, t):
    return p[1] + np.interp(t - p[0], t_pred, doppler)
r = least_squares(lambda p: model(p, tm) - fm, [150, -5000], loss="soft_l1", f_scale=500)
for _ in range(2):
    res = fm - model(r.x, tm)
    keep = np.abs(res) < 3.5 * 1.4826 * np.median(np.abs(res))
    r = least_squares(lambda p: model(p, tm[keep]) - fm[keep], r.x, loss="soft_l1", f_scale=500)
res = fm - model(r.x, tm)
rms = np.sqrt(np.mean(res[keep]**2))
print("strong rows %d, bursts %d; fit t0 %.2f s, offset %.0f Hz, rms %.0f Hz on %d of %d"
      % (strong.sum(), len(tm), r.x[0], r.x[1], rms, keep.sum(), len(tm)))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.9), layout="constrained", gridspec_kw=dict(width_ratios=[1.45, 1]))
Z = wf["Zdb"].astype(float)
show_waterfall(a1, Z, wf["f"]/1e3, wf["t_wf"][0], wf["t_wf"][-1], np.percentile(Z, 45), np.percentile(Z, 99.8))
a1.grid(False)
tt = np.linspace(wf["t_wf"][0], wf["t_wf"][-1], 600)
a1.plot(model(r.x, tt)/1e3, tt, color=MAG, lw=1.1, ls="--", label="SGP4, shifted")
a1.plot(fm/1e3, tm, "o", ms=2.6, mfc="none", mec="white", mew=0.6, label="burst means")
a1.set_xlim(-25, 25); a1.set_ylim(wf["t_wf"][-1], wf["t_wf"][0])
a1.set_xlabel("offset from 401.025 MHz (kHz)"); a1.set_ylabel("time in recording (s)")
a1.set_title("Prediction on the waterfall", fontsize=8)
leg = a1.legend(loc="lower right", fontsize=7, handlelength=1.5, frameon=True, framealpha=0.85, edgecolor="none")
a2.axvline(0, color=INK, lw=0.6)
a2.plot(res[keep], tm[keep], "o", ms=2.6, color=TEAL)
a2.plot(res[~keep], tm[~keep], "x", ms=4, color=MAG, mew=1.0)
a2.set_ylim(wf["t_wf"][-1], wf["t_wf"][0]); a2.set_xlim(-1200, 1200); a2.set_xticks([-1000, 0, 1000])
a2.set_xlabel("measured − predicted (Hz)", fontsize=7.5); a2.tick_params(labelleft=False)
a2.set_title(f"Residual, rms {rms:.0f} Hz", fontsize=8)
save(fig, "lab04_overlay")
