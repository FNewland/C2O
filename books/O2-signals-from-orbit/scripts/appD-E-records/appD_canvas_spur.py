"""appD_canvas_spur: the CANVAS spur at -43.34 kHz as a clock. Runs the project's analysis/phase_a/spur_phase_jumps.py
algorithm (2 ms blocks, jump = phase step off the median by > max(6 robust sd, 0.6 rad)) on canvas_chan100k.cf32,
and the same detector on a synthetic tone in white noise of the recording's power (the control)."""
from _sr1 import *
import numpy as np
fs, blk, f0 = 1e5, 200, -43347.0
x = np.memmap(DATA + "/recordings/canvas_chan100k.cf32", dtype=np.complex64, mode="r")
def spur(x, f0):
    N = 2 ** 20; n = np.arange(N)
    F = np.fft.fftshift(np.fft.fft(np.asarray(x[:N]) * np.exp(-2j * np.pi * f0 * n / fs) * np.hanning(N)))
    fr = np.fft.fftshift(np.fft.fftfreq(N, 1 / fs)); m = np.abs(fr) < 50
    f1 = f0 + fr[m][np.argmax(np.abs(F[m]))]
    out, CH = [], blk * 5000
    for s0 in range(0, x.size - CH, CH):
        n = np.arange(s0, s0 + CH)
        y = np.asarray(x[s0:s0 + CH], dtype=np.complex128) * np.exp(-2j * np.pi * f1 * n / fs)
        out.append(y.reshape(-1, blk).mean(1))
    z = np.concatenate(out); t = np.arange(z.size) * blk / fs
    d = np.angle(z[1:] * np.conj(z[:-1])); med = np.median(d); mad = 1.4826 * np.median(np.abs(d - med))
    J = t[np.where(np.abs(d - med) > max(6 * mad, 0.6))[0] + 1]
    return f1, z, t, J
f1, z, t, J = spur(x, f0)
dt = np.diff(J) * 1e3
# control: a steady tone at the same frequency and the recording's spur amplitude, in white noise of the file's power
rng = np.random.default_rng(1); n = np.arange(x.size)
amp = np.abs(np.mean(z)) if False else np.median(np.abs(z))
sig = np.sqrt(np.mean(np.abs(np.asarray(x[:2 ** 22])) ** 2) / 2)
xc = (amp * np.exp(2j * np.pi * f1 * n / fs) + sig * (rng.standard_normal(x.size) + 1j * rng.standard_normal(x.size))).astype(np.complex64)
_, _, _, Jc = spur(xc, f0)
print("spur %.1f Hz, %d jumps in %.0f s (%.2f/s), share 62-70 ms %.2f, 128-136 ms %.2f, control jumps %d" % (
    f1, J.size, t[-1], J.size / t[-1], np.mean((dt > 62) & (dt < 70)), np.mean((dt > 128) & (dt < 136)), Jc.size))
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.5))
i0 = int(40 / (blk / fs)); i1 = i0 + int(1 / (blk / fs))
ph = np.unwrap(np.angle(z[i0:i1])); ph -= ph[0]
tt = (t[i0:i1] - 40) * 1e3
jj = (J[(J >= 40) & (J < 41)] - 40) * 1e3
a.plot(jj, np.full(jj.size, 3.2), "v", color=MAG, ms=3.2, clip_on=False)
a.plot(tt, ph, color=TEAL, lw=0.9)
a.set_xlabel("time after 40 s (ms)"); a.set_ylabel("spur phase, unwrapped (rad)")
a.text(0.04, 0.06, "triangles: flagged\njumps", transform=a.transAxes, color=MAG, fontsize=7.2, ha="left")
a.set_ylim(-34, 4.5)
a.set_title("1 s of the spur's phase", fontsize=7.5, loc="left")
for lo, hi in ((62, 70), (128, 136)):
    b.axvspan(lo, hi, color=COLORS["band_2"], lw=0, zorder=0)
b.hist(dt, bins=np.arange(0, 302, 4), color=GREY, zorder=2)
b.set_xlabel("interval between jumps (ms)"); b.set_ylabel("count")
b.set_xlim(-5, 300)
b.set_title("%d jumps in %.0f s" % (J.size, t[-1]), fontsize=7.5, loc="left")
b.text(0.97, 0.60, "control tone:\n%d jumps" % Jc.size, transform=b.transAxes, ha="right", va="top", fontsize=7.2, color=GREY)
b.text(72, 640, "62–70 ms: %d %%" % round(100 * np.mean((dt > 62) & (dt < 70))), fontsize=7.2, color=MAG)
b.text(138, 230, "128–136 ms:\n%d %%" % round(100 * np.mean((dt > 128) & (dt < 136))), fontsize=7.2, color=MAG)
fig.tight_layout(w_pad=0.8)
save(fig, "appD_canvas_spur")
