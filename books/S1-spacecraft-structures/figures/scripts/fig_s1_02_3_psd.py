"""Fig 2.3 -- random spectra redrawn from breakpoints (NUMBERS H3; ch02 script)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch02_environments")["WE2_2"]
fq = np.geomspace(20, 2000, 2000)


def asd(f, p):
    return np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))


spx_f = [20, 50, 700, 800, 925, 2000]; spx_p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]
wm = np.array(r["wm_breakpoints"])
q_f = [20, 50, 800, 2000]; q_p = [0.026, 0.16, 0.16, 0.026]
mpe = asd(spx_f, spx_p); wmv = asd(wm[:, 0], wm[:, 1]); env = np.maximum(2 * mpe, wmv)
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.loglog(fq, asd(q_f, q_p), color=C[6], lw=1.2, label=f"GEVS Table 2.4-3 qualification ({r['gevs_qual_grms']:.1f} g rms)")
ax.loglog(fq, wmv, color=C[2], lw=1.2, ls="--", label=f"GEVS workmanship, Table 2.4-4 ({r['wm_grms']:.2f} g rms)")
ax.loglog(fq, mpe, color=C[0], lw=1.2, ls=":", label=f"SpaceX rideshare MPE ({r['spx_grms']:.2f} g rms)")
ax.loglog(fq, 2 * mpe, color=C[0], lw=1.0, ls="-.", label=f"MPE + 3 dB ({r['spx_plus3dB']:.2f} g rms)")
ax.loglog(fq, env, color=C[1], lw=2.2, label=f"EOSAT-1 protoflight envelope ({r['env_grms']:.2f} g rms)")
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("ASD (g$^2$/Hz)")
ax.set_xlim(20, 2000); ax.set_ylim(0.004, 0.3)
ax.legend(fontsize=7, loc="lower center")
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_02_3_psd")
