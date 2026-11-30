"""Lab 8 step 3: waterfall of the CANVAS file, 1024-point FFTs, 10 averaged per row (102 ms).
Time runs down, frequency across (series waterfall convention)."""
from sr3_common import *
import lab08_explore as L
apply_style()
R = L.rows(); R = R[:len(R)//10*10].reshape(-1, 10, L.N).mean(1)
Z = 10*np.log10(R); T = len(R)*10*L.N/L.fs
fig, ax = plt.subplots(figsize=(W, 3.3), layout="constrained")
med = np.median(Z)
show_waterfall(ax, Z, L.f/1e3, 0, T, med-3, med+12)
ax.grid(False); ax.set_xticks([-40, -20, 0, 20, 40])
ax.set_xlabel("offset from 437.25 MHz (kHz)"); ax.set_ylabel("time in recording (s)")
ax.set_title("1024-point FFTs, 10 averaged per row (102 ms)", fontsize=8)
ax.annotate("spur", xy=(-43.4, 15), xytext=(-36, 8), color="white", fontsize=7.5, va="center",
            arrowprops=dict(arrowstyle="-", color="white", lw=0.6))
save(fig, "lab08_waterfall")
