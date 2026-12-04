"""Figure 14.3: telemetry recorded in the fault-injection campaign (analysis/results_ch14_traces.json):
(a) watchdog bite in NOMINAL, OBC left in the bootloader; (b) five crashes 40 s apart."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import json
apply()
tr = json.loads((ANALYSIS / "results_ch14_traces.json").read_text())
fig, axs = plt.subplots(3, 2, figsize=(7.4, 4.0), sharex="col")
for col, key, title in ((0, "wd_nominal", "(a) watchdog_reset in NOMINAL"), (1, "five_crashes", "(b) five obc_crash, 40 s apart")):
    t = [x[0] for x in tr[key]]
    def g(k): return [x[1][k] for x in tr[key]]
    axs[0, col].step(t, g("sw_image"), where="post", color=C["blue"]); axs[0, col].set_ylabel("sw_image")
    axs[0, col].set_yticks([0, 1]); axs[0, col].set_title(title, fontsize=8.5)
    axs[1, col].step(t, g("reboot"), where="post", color=C["red"]); axs[1, col].set_ylabel("reboot_count")
    axs[2, col].plot(t, g("uptime"), color=C["green"]); axs[2, col].set_ylabel("uptime (s)")
    axs[2, col].set_xlabel("time after first injection (s)")
axs[1, 1].axhline(4.5, color=C["grey"], ls="--", lw=0.8)
axs[1, 1].text(2, 4.6, "FDIR: reboot_count > 4", fontsize=6.5, color=C["grey"])
fig.align_ylabels(axs[:, 0]); fig.tight_layout()
save(fig, "fig_S6_14_3_injection_trace")
