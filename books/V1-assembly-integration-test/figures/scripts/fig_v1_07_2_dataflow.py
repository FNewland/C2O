"""Fig 7.2 Data flow from a test telecommand to the test report through the MCS modules."""
import matplotlib.pyplot as plt
from _v1b_style import apply, save, box, arrow, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2
apply()
fig, ax = plt.subplots(figsize=(7.4, 3.0)); ax.set_xlim(0, 14); ax.set_ylim(0, 4.6); ax.axis("off")
top = [("procedure_runner\n(step, verify,\ngo/no-go)", BAND), ("tc_manager\n(encode PUS TC,\nS1 tracking)", BAND), ("framing / link\n(CCSDS frames,\numbilical or RF)", BAND), ("Spacecraft\n(OBC executes,\nS1.1/S1.7 reports)", BAND2)]
bot = [("Test report\n(per-step result,\ntimes, config hash)", "white"), ("tm_archive\n(raw packets,\nevents, as-run log)", BAND), ("tm_processor\n(decommutate,\nlimits, AIT set)", BAND), ("TM packets\n(HK SIDs, events,\nS1 reports)", BAND2)]
for i, (t, c) in enumerate(top):
    box(ax, 0.3 + i * 3.45, 2.6, 2.8, 1.6, t, fc=c, fs=7)
    if i < 3:
        arrow(ax, 3.1 + i * 3.45, 3.4, 3.75 + i * 3.45, 3.4)
for i, (t, c) in enumerate(bot):
    box(ax, 0.3 + i * 3.45, 0.3, 2.8, 1.6, t, fc=c, fs=7)
    if i < 3:
        arrow(ax, 3.75 + i * 3.45, 1.1, 3.1 + i * 3.45, 1.1)
arrow(ax, 12.1, 2.6, 12.1, 1.9)
arrow(ax, 8.6, 1.9, 1.7, 2.6, color=BLUE, ls="--"); ax.text(4.9, 2.35, "verification values back to the runner", fontsize=6.8, color=BLUE, rotation=8)
save(fig, "fig_v1_07_2_dataflow")
