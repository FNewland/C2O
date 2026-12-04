"""Fig 9.2 -- input PSD, transmissibility squared and response PSD for WE 9.1 (ch09_random_response)."""
import sys
from pathlib import Path

import numpy as np
from _style import C, analysis, plt, save

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
from ch09_psd import T2_abs, envelope  # noqa: E402

r = analysis("ch09_random_response")["we91"]
fq = np.geomspace(20, 2000, 4000)
inp = envelope(fq)
T2 = T2_abs(fq, r["fn_Hz"], r["Q"])
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.loglog(fq, inp, color=C[0], lw=1.6, label=f"Input: protoflight envelope (8.19 g rms)")
ax.loglog(fq, inp * T2, color=C[1], lw=2.0, label=f"Response at imager CG ({r['grms_exact']:.2f} g rms)")
ax2 = ax.twinx()
ax2.loglog(fq, T2, color=C[6], lw=1.0, ls="--", label="Transmissibility squared, $f_n$ = 300 Hz, Q = 10")
ax2.set_ylabel("Transmissibility squared (–)", color="#555555")
ax2.spines["right"].set_visible(True)
ax2.set_ylim(1e-3, 1e3)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("ASD (g$^2$/Hz)")
ax.set_xlim(20, 2000)
ax.set_ylim(1e-4, 10)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=7.5, loc="upper left")
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_09_2_response_psd")
