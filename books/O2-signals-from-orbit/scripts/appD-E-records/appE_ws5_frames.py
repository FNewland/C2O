"""appE_ws5_frames: frames with a valid CRC per true Es/N0 point on the corrected flowgraph's files (WS5).
Data: analysis/ws5/results/ws5_summary.json ('frames' for the 30 s continuous files: valid / transmitted;
'gated_frames' for the keyed copies: numpy checker and satlink-rx2 --profile g3ruh, over the frames sent in
'on' windows). Noise-only control arms: 0 valid frames at every point (ctrl / checker_ctrl / rx2_ctrl).
As analysis/ws5/figures.py F4, with neutral legend wording."""
from _sr1 import *
import numpy as np
S = J("analysis/ws5/results/ws5_summary.json")
fig, ax = plt.subplots(figsize=(W, 2.75))
for setn, col, mk, lab in (("leo_asm", TEAL, "o", "ASM + PUS container, 30 s files (checker)"),
                           ("leo_ax25", GREEN, "s", "AX.25/HDLC, 30 s files (checker)")):
    F = S["frames"][setn]; es = sorted(F, key=float)
    ax.plot([float(e) for e in es], [100 * F[e]["valid"] / F[e]["ntx"] for e in es], "-" + mk, color=col, ms=3, lw=1.1, label=lab)
G = S["gated_frames"]; es = sorted(G, key=float)
ax.plot([float(e) for e in es], [100 * G[e]["checker"] / max(1, G[e]["on_frames"]) for e in es], "--D", color=GREEN, mfc="white",
        ms=3, lw=1.0, label="AX.25, keyed 30 % duty (checker)")
er = [e for e in es if "rx2" in G[e]]
ax.plot([float(e) for e in er], [100 * G[e]["rx2"] / max(1, G[e]["on_frames"]) for e in er], "-P", color=ORANGE, ms=4.5, lw=1.1,
        label="AX.25, keyed, satlink-rx2 --profile g3ruh")
ax.set_xlabel("$E_s/N_0$ (dB), true"); ax.set_ylabel("frames with valid CRC\n(% of transmitted)")
ax.set_ylim(-3, 105); ax.set_xlim(-3, 21)
ax.legend(loc="upper left", fontsize=7, handlelength=2.0, borderaxespad=0.1)
fig.tight_layout()
save(fig, "appE_ws5_frames")
ctrl = sum(S["frames"][s][e]["ctrl"] for s in ("leo_asm", "leo_ax25") for e in S["frames"][s]) + \
    sum(G[e].get("checker_ctrl", 0) + (G[e].get("rx2_ctrl") or 0) for e in G)
print("control valid frames, all arms:", ctrl)
