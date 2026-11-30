"""Lab 8 step 4: 2 s without a burst (30-32 s) decimated by 4 to 25 kS/s, with and without the 129-tap 10 kHz
low-pass. The -43359 Hz spur aliases to +6641 Hz predicted, +6665 Hz measured (1024-point FFT, 24.4 Hz bins)."""
from sr3_common import *
import lab08_explore as L
apply_style()
_, fsp, _, _ = L.step2()
f2, Pf, Pr, fm = L.step4()
pred = ((fsp + 12500) % 25000) - 12500
print("predicted %+.0f Hz, measured %+.0f Hz" % (pred, fm))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.2), sharey=True, layout="constrained")
a1.plot(f2/1e3, 10*np.log10(Pf/np.median(Pf)), color=TEAL, lw=0.7)
a2.plot(f2/1e3, 10*np.log10(Pr/np.median(Pr)), color=MAG, lw=0.7)
a2.annotate(f"spur aliased\nto {fm/1e3:+.1f} kHz", xy=(fm/1e3, 17.5), xytext=(-11.5, 21), fontsize=7.5, va="center",
            arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkB=1.5))
a1.set_title("low-pass, then keep every 4th", fontsize=8); a2.set_title("every 4th, no filter", fontsize=8)
for a in (a1, a2):
    a.set_xlim(-12.5, 12.5); a.set_xticks([-10, -5, 0, 5, 10]); a.set_xlabel("frequency (kHz), at 25 kS/s")
a1.set_ylim(-10, 28); a1.set_ylabel("power (dB re median)")
save(fig, "lab08_alias")
