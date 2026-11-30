"""appD_units: left, an SNR estimator on differential products reads m = g^2/(2g+1) (closed form) against a
200 000-symbol simulation (data-wiped products s_k s*_{k-1}; m = |mean|^2 / variance); right, one FUNcube-1 pass
averaged two ways over the codeword window, from the correction record
analysis/three_passes/funcube/FUNCUBE2.md (table 'peak frame-averaged Es/N0 ...')."""
from _sr1 import *
import numpy as np
rng = np.random.default_rng(7)
g_db = np.arange(-4, 13, 1.0); g = 10 ** (g_db / 10)
mth = 10 * np.log10(g ** 2 / (2 * g + 1))
msim = []
Nsym = 200_000
for gi in g:
    b = rng.choice([-1.0, 1.0], Nsym); A = np.sqrt(gi)
    s = A * b + (rng.standard_normal(Nsym) + 1j * rng.standard_normal(Nsym)) / np.sqrt(2)
    p = s[1:] * np.conj(s[:-1]) * b[1:] * b[:-1]
    msim.append(10 * np.log10(np.abs(p.mean()) ** 2 / np.var(p)))
msim = np.array(msim)
print("max |sim - closed form| = %.3f dB; gap range %.2f..%.2f dB" % (np.max(np.abs(msim - mth)), (g_db - mth).min(), (g_db - mth).max()))
rec = [("peak frame-averaged $E_s/N_0$ (dB)", 3.92, 5.51), ("longest run above +3 dB (s)", 1.0, 15.5),
       ("total time above +3 dB (s)", 4.5, 22.0)]
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw=dict(width_ratios=[1, 1.05]))
gg = np.linspace(-4, 12, 200); G = 10 ** (gg / 10)
a.plot(gg, gg, "--", color=GREY, lw=1.0, label="true $E_s/N_0$")
a.plot(gg, 10 * np.log10(G ** 2 / (2 * G + 1)), color=TEAL, lw=1.2, label="differential\nreading,\n$g^2/(2g+1)$")
a.plot(g_db, msim, "o", color=MAG, ms=3, label="simulation")
a.set_xlabel("true $E_s/N_0$ (dB)"); a.set_ylabel("estimator output (dB)")
a.legend(loc="lower right", fontsize=7, handlelength=1.5, borderaxespad=0.1)
y = np.arange(3)[::-1] * 1.5; h = 0.38
for yi, (l, dbv, lin) in zip(y, rec):
    b.barh(yi, lin, h, color=TEAL)
    b.barh(yi - h, dbv, h, color=ORANGE, hatch="////", edgecolor="white", lw=0)
    fmt = "%.2f" if "peak" in l else "%g"
    b.text(lin + 0.4, yi, fmt % lin, va="center", fontsize=7.2)
    b.text(dbv + 0.4, yi - h, fmt % dbv, va="center", fontsize=7.2)
    b.text(0, yi + h * 0.62, l, va="bottom", fontsize=7.2)
b.set_yticks([]); b.set_ylim(-0.75, 3.75); b.set_xlim(0, 26.5); b.grid(axis="y", visible=False)
b.spines["left"].set_visible(False)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=TEAL, label="averaged in linear units"),
                    Patch(facecolor=ORANGE, hatch="////", edgecolor="white", label="averaged in dB, −99 dB for empty blocks")],
           loc="lower right", bbox_to_anchor=(1.0, 0.0), fontsize=7, handlelength=1.2, ncol=1)
fig.tight_layout(rect=(0, 0.13, 1, 1), w_pad=0.6)

save(fig, "appD_units")
