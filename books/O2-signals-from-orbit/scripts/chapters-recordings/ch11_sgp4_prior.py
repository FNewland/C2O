"""ch11_sgp4_prior: two orbit priors for the 4 Aug 2026 T-MicroSat-2 pass. Measured: one x^2 carrier per burst
(Lab 10/11 burst list, < 1 s, flyby-fit outliers > 100 Hz dropped). SGP4 (Skyfield) range-rate Doppler from the
fresh TLE (epoch 26215.86, 3 Aug 20:43 UTC; two numbers fitted: file start time and offset) and from a stale one
(epoch 26277.43, 4 Oct 10:18 UTC, from SatNOGS observation 15122742) with the same start time and offset."""
from sfo_data import *
from sgp4_pass import doppler, TLE_FRESH
from carrier_pipeline import carriers, flyby
from scipy.optimize import least_squares
import matplotlib.pyplot as plt
apply_style()
TLE_STALE = ("1 68433U 26067T   26277.42958298  .00003056  00000-0  15249-3 0  9994",
             "2 68433  97.4701 234.2657 0007136  52.8142 307.3743 15.18251323 28505")
d = carriers(); T = (d["s"] + d["e"]) / 2; F = d["F"]; dur = d["e"] - d["s"]
sel = (dur > 0.05) & (dur < 1.0); T, F = T[sel], F[sel]
r = least_squares(lambda p: flyby(p, T) - F, [-6000, 9800, 0.013, 150], loss="soft_l1", f_scale=50)
good = np.abs(flyby(r.x, T) - F) < 100
r = least_squares(lambda p: flyby(p, T[good]) - F[good], r.x)
T, F = T[good], F[good]
tq = np.arange(0, 900, 0.5)
dop, _, dist = doppler(TLE_FRESH, tq); k = dist.argmin()
dps, _, dists = doppler(TLE_STALE, tq); ks = dists.argmin()
pred = lambda p, t, dp: p[0] + np.interp(t + p[1], tq, dp)
al = least_squares(lambda p: pred(p, T, dop) - F, [r.x[0], tq[k] - r.x[3]])
rf = pred(al.x, T, dop) - F; rs = pred(al.x, T, dps) - F
st = 15 * 60 + al.x[1]
print("%d bursts; file start 08:%02d:%04.1f UTC; offset %.0f Hz; fresh rms %.1f Hz; stale TCA %+.1f s, rms %.2f kHz, worst %.2f kHz"
      % (len(T), st // 60, st % 60, al.x[0], np.sqrt(np.mean(rf ** 2)), tq[ks] - tq[k], np.sqrt(np.mean(rs ** 2)) / 1e3,
         np.abs(rs).max() / 1e3))
tt = np.linspace(0, 301, 600)
fig, (a, b) = plt.subplots(2, 1, figsize=(4.43, 3.6), sharex=True, gridspec_kw=dict(height_ratios=[1.5, 1]))
a.plot(tt, pred(al.x, tt, dop) / 1e3, color=INK, lw=1.0, label="SGP4, TLE of 3 Aug (2 numbers fitted)")
a.plot(tt, pred(al.x, tt, dps) / 1e3, color=GREY, lw=1.2, ls="--", label="SGP4, TLE of 4 Oct, same start")
a.plot(T, F / 1e3, "o", ms=2.2, color=TEAL, mec="none", label="measured, one per burst")
a.set_ylabel("carrier offset (kHz)"); a.set_ylim(-16.5, 6)
a.legend(loc="lower left", handlelength=1.6, borderaxespad=0.1, fontsize=7)
b.plot(T, rs, "o", ms=2.0, color=GREY, mec="none", label="4 Oct TLE: rms %.1f kHz" % (np.sqrt(np.mean(rs ** 2)) / 1e3))
b.plot(T, rf, "o", ms=2.0, color=INK, mec="none", label="3 Aug TLE: rms %.0f Hz" % np.sqrt(np.mean(rf ** 2)))
b.axhline(0, color=GREY, lw=0.6)
b.set_yscale("symlog", linthresh=100); b.set_ylim(-300, 3e4)
b.set_yticks([-100, 0, 100, 1000, 10000]); b.set_yticklabels(["−100", "0", "100", "1000", "10 000"])
b.set_ylabel("prediction −\nmeasured (Hz)", linespacing=1.1); b.set_xlabel("time into the recording (s)")
b.legend(loc="center right", handlelength=0.8, markerscale=1.8, borderaxespad=0.1, fontsize=7)
fig.tight_layout(h_pad=0.5)
save(fig, "ch11_sgp4_prior")
