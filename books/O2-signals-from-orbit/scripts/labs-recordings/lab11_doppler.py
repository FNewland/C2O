"""Lab 11 figure: the measured Doppler curve (x^2 line-pair carrier per burst), the flyby fit and the SGP4
prediction with start time and offset fitted; bottom, model minus measurement. Runs the lab's own code
(lab11_doppler_lab.py; needs bursts.npy from lab10_detect.py in SR3_TMP)."""
import os, runpy
from sr3_common import *
tmp = os.environ.get("SR3_TMP", "build/script_cache"); os.chdir(tmp)
if not os.path.exists("bursts.npy"):
    runpy.run_path(os.path.join(OUT, "lab10_detect.py"))
G = runpy.run_path(os.path.join(OUT, "lab11_doppler_lab.py"))
apply_style()
T, F, good, fitx, flyby, pred, al = G["T"], G["F"], G["good"], G["fit"].x, G["flyby"], G["pred"], G["al"]
foff = fitx[0]
tt = np.linspace(0, 301, 600)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 3.4), sharex=True, layout="constrained", gridspec_kw=dict(height_ratios=[1.5, 1]))
a1.plot(tt, (flyby(fitx, tt)-foff)/1e3, color=MAG, lw=1.1, label="flyby fit")
a1.plot(tt, (pred(al.x, tt)-al.x[0])/1e3, color=INK, lw=0.9, ls="--", label="SGP4 (Lab 4 TLE), start time fitted")
a1.plot(T[good], (F[good]-foff)/1e3, "o", ms=2.6, color=TEAL, mec="none", label=f"measured, {good.sum()} bursts (offset {foff:.0f} Hz removed)".replace("-", "−"))
a1.set_ylabel("Doppler (kHz)"); a1.set_ylim(-10, 10)
a1.set_title("The Doppler curve of the T-MicroSat-2 pass", fontsize=8.5)
a1.legend(loc="lower left", fontsize=7, handlelength=1.6, borderaxespad=0.1)
rf = flyby(fitx, T[good]) - F[good]; rp = pred(al.x, T[good]) - F[good]
a2.axhline(0, color=GREY, lw=0.6)
a2.plot(T[good], rf, "o", ms=2.6, color=MAG, mec="none", label=f"flyby fit: rms {np.sqrt(np.mean(rf**2)):.1f} Hz")
a2.plot(T[good], rp, "s", ms=2.4, mfc="none", mec=INK, mew=0.6, label=f"SGP4: rms {np.sqrt(np.mean(rp**2)):.0f} Hz")
a2.set_ylim(-30, 45); a2.set_xlim(-5, 305)
a2.set_xlabel("time into the recording (s)"); a2.set_ylabel("model − measured (Hz)", fontsize=7.5)
a2.legend(loc="upper left", ncol=2, fontsize=7, handlelength=1.2, borderaxespad=0.1)
save(fig, "lab11_doppler")
