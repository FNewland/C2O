"""Fig 8.2 Expected bus current steps during sequential power-on at 28.8 V, with ±10 % pass bands and the 24.0 V
and 33.4 V envelopes. Data: analysis/out_v1b/ch08_profile.json (from eps.yaml, aocs.yaml)."""
import json, numpy as np
import matplotlib.pyplot as plt
from _v1b_style import apply, save, ANALYSIS, INK, BLUE, ORANGE, GREY, BAND, LIGHT
apply()
pr = json.loads((ANALYSIS / "out_v1b" / "ch08_profile.json").read_text())
fig, ax = plt.subplots(figsize=(7.2, 3.8))
x = np.arange(len(pr))
I = np.array([p["I_nom_A"] for p in pr]); Imin = np.array([p["I_min_A"] for p in pr]); Icap = np.array([p["I_cap_A"] for p in pr])
for i in x:
    ax.fill_between([i - 0.4, i + 0.4], I[i] * 0.9, I[i] * 1.1, color=BAND, lw=0)
    ax.plot([i - 0.4, i + 0.4], [I[i]] * 2, color=BLUE, lw=2)
    ax.plot([i - 0.4, i + 0.4], [Imin[i]] * 2, color=ORANGE, lw=0.8, ls="--")
    ax.plot([i - 0.4, i + 0.4], [Icap[i]] * 2, color=GREY, lw=0.8, ls=":")
    ax.text(i, Imin[i] + 0.04, f"{pr[i]['P_W']:.1f} W", ha="center", fontsize=6.8)
ax.set_xticks(x); ax.set_xticklabels([p["step"] for p in pr]); ax.set_xlabel("Power-on step (see Table 8.4)")
ax.set_ylabel("Bus current (A)"); ax.set_ylim(0, 2.6)
ax.plot([], [], color=BLUE, lw=2, label="predicted at 28.8 V, band ±10 %")
ax.plot([], [], color=ORANGE, ls="--", label="at 24.0 V (empty battery)")
ax.plot([], [], color=GREY, ls=":", label="at 33.4 V (bus cap)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
save(fig, "fig_v1_08_2_power_on")
