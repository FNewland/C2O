"""Lab 8 step 2: average spectrum of the whole CANVAS file (22118 1024-point Hann FFTs), dB re median."""
from sr3_common import *
import lab08_explore as L
apply_style()
P, fsp, lvl, nfft = L.step2()
print("spur %.0f Hz, %.1f dB above the floor, %d FFTs" % (fsp, lvl, nfft))
d = 10*np.log10(P/np.median(P))
fig, ax = plt.subplots(figsize=(W, 2.3), layout="constrained")
ax.plot(L.f/1e3, d, color=TEAL, lw=0.9)
ax.annotate(f"steady spur, {fsp/1e3:.1f} kHz,\n{lvl:.1f} dB above the floor".replace("-", "−"), xy=(fsp/1e3, lvl), xytext=(-38, 11),
            fontsize=7.5, va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkB=1.5))
ax.set_xlim(-51, 51); ax.set_ylim(-26, 20); ax.set_xticks([-40, -20, 0, 20, 40])
ax.set_xlabel("offset from 437.25 MHz (kHz)"); ax.set_ylabel("power (dB re median)")
ax.set_title("Average spectrum of the whole CANVAS file")
save(fig, "lab08_spectrum")
