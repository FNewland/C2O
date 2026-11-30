"""ch10_floor_spectrogram: T-MicroSat-2, 34.3-38.3 s. Top: each 20.48 ms x 48.8 Hz cell (rectangular 2048-pt FFT)
divided by the rolling +-5 s median of its own bin (x ln 2). Bottom: the floor on 2-28 s re its median.
Pipeline as printed in Lab 10, steps 1-2 (lab10_pipeline.py)."""
from sfo_data import *
from lab10_pipeline import run
import matplotlib.pyplot as plt
apply_style()
d = run(); f = d["f"] / 1e3; Zc = d["Zcut"]; tc = d["tcut"]; qf = d["qf"]
q = 10 * np.log10(qf / np.median(qf))
print("floor at +48 kHz %.1f dB, at -48 kHz %.1f dB" % (q[np.argmin(abs(f - 48))], q[np.argmin(abs(f + 48))]))
m = np.abs(f) <= 12
fig = plt.figure(figsize=(4.43, 3.7))
gs = fig.add_gridspec(2, 2, height_ratios=[2.2, 1], width_ratios=[1, 0.03], hspace=0.62, wspace=0.04)
a = fig.add_subplot(gs[0, 0]); ca = fig.add_subplot(gs[0, 1]); b = fig.add_subplot(gs[1, 0])
dt = tc[1] - tc[0]
im = a.imshow(10 * np.log10(Zc[:, m]), origin="upper", aspect="auto", cmap="viridis", vmin=-2, vmax=10,
              extent=[f[m][0], f[m][-1], tc[-1] + dt / 2, tc[0] - dt / 2], interpolation="nearest", rasterized=True)
a.grid(False)
a.set_ylabel("time (s)"); a.set_xlabel("frequency (kHz)")
a.set_title("Each cell ÷ the ±5 s median of its own bin")
cb = fig.colorbar(im, cax=ca); cb.set_label("cell / floor (dB)"); cb.outline.set_linewidth(0.5)
b.plot(f, q, color=TEAL, lw=1.0)
b.set_xlim(-50, 50); b.set_ylim(-22, 3)
b.set_xlabel("frequency (kHz)"); b.set_ylabel("floor (dB)")
b.set_title("The floor itself, 2–28 s")
fig.subplots_adjust(left=0.13, right=0.88, top=0.93, bottom=0.12)
save(fig, "ch10_floor_spectrogram")
