"""appD_overturned: four claims, first measurement against re-measurement.
Values: RESULTS.md section 7 (superseded claims). GMSK: first = STAGES.md 7 end-to-end CPM penalty 3.51 dB;
re-measured = the acquisition share, 0.29 dB, from analysis/blind_reception/negative/raw/sc_cpm_diag_random.json
(gmsk_blind 42.00 - gmsk_oracle 41.71 dB-Hz). In that matched experiment the blind GMSK penalty is 3.60 dB
= 3.14 (pairwise differential decode) + 0.29 (acquisition) + 0.17 (left with a joint trellis)."""
from _sr1 import *
import numpy as np
d = J("analysis/blind_reception/negative/raw/sc_cpm_diag_random.json")["thresholds"]
acq = d["gmsk_blind"] - d["gmsk_oracle"]
diff = d["gmsk_oracle"] - d["gmsk_or_joint"]
res = d["gmsk_or_joint"] - d["bpsk_oracle"]
tot = d["gmsk_blind"] - d["bpsk_oracle"]
print("GMSK diag: total %.2f = diff %.2f + acq %.2f + residual %.2f" % (tot, diff, acq, res))
rows = [("frame-integrating detector\n(gain over shipped detector)", 4.08, -1.73),
        ("likelihood frame-sync rule\n(gain over shipped rule)", 1.68, 0.08),
        ("GMSK loss blamed on\nacquisition (its share)", 3.51, round(acq, 2)),
        ("knowing the symbol rate\n(BPSK ladder step)", 2.20, 0.00)]
fig, ax = plt.subplots(figsize=(W, 2.5))
y = np.arange(len(rows))[::-1]
for yi, (l, a, b) in zip(y, rows):
    ax.plot([b, a], [yi, yi], color=GREY, lw=1.0, zorder=1)
    ax.scatter([a], [yi], s=28, color=ORANGE, zorder=3, marker="o")
    ax.scatter([b], [yi], s=26, color=TEAL, zorder=3, marker="s")
    ax.text(a, yi + 0.2, "%+.2f" % a, ha="center", va="bottom", fontsize=7.2)
    ax.text(b - 0.16, yi, ("%+.2f" % b).replace("-", "\u2212"), ha="right", va="center", fontsize=7.2, color=TEAL)
ax.axvline(0, color=INK, lw=0.7)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=7.2); ax.tick_params(axis="y", length=0)
ax.set_ylim(-0.5, len(rows) - 0.4); ax.set_xlim(-3.0, 4.8)
ax.set_xlabel("dB"); ax.grid(axis="y", visible=False)
ax.scatter([], [], s=28, color=ORANGE, label="first claimed"); ax.scatter([], [], s=26, color=TEAL, marker="s", label="after re-measurement")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 0.99), ncol=2, fontsize=7.2, handletextpad=0.3)
fig.tight_layout()
save(fig, "appD_overturned")
