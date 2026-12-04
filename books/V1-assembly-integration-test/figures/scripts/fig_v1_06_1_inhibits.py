"""Fig 6.1 EOSAT-1 safe states and inhibits from integration to first transmission.
Data: simulation.yaml separation timer (1800 s), CDS-14.1 30/45 min rules, V1-X16 beacon at ~31 min."""
import matplotlib.pyplot as plt
import yaml
from _v1b_style import apply, save, box, arrow, EOSAT1, INK, BLUE, ORANGE, GREEN, GREY, BAND, BAND2, RED
apply()
t_sep = yaml.safe_load((EOSAT1 / "simulation.yaml").read_text())["phases"]["separation_timer_s"] / 60
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 5.0), gridspec_kw={"height_ratios": [1.15, 1]})
a1.set_xlim(0, 10); a1.set_ylim(0, 3.2); a1.axis("off")
states = [("Integration\n(bench)", "RBF pin IN\nbattery isolated\nEGSE power via\numbilical", BAND),
          ("Stowed for test\nor transport", "RBF IN, battery\nat storage SoC,\nTX inhibited in\nsoftware", BAND),
          ("Integrated in\ndispenser", "RBF OUT at last\naccess; deployment\nswitches held\ndepressed", BAND2),
          ("Separated", "Switches released:\npower on, timer\nstarts, deploy and\nRF still inhibited", BAND2),
          ("Timer expired", "Deploy burn wires;\nRF allowed (after\ninhibits clear)", "white")]
for i, (h, t, c) in enumerate(states):
    x = 0.1 + i * 2.0
    box(a1, x, 1.25, 1.75, 1.7, "", fc=c)
    a1.text(x + 0.875, 2.65, h, ha="center", va="center", fontsize=7.5, weight="bold")
    a1.text(x + 0.875, 1.8, t, ha="center", va="center", fontsize=6.5)
    if i < 4:
        arrow(a1, x + 1.75, 2.1, x + 2.0, 2.1)
a1.text(0.1, 0.75, "Inhibits in series on the deployment and RF paths: deployment switches (CDS), RBF pin, separation timer,\n"
        "software TX enable; LSP-REQ-317.01 asks for three independent inhibits on RF transmission.", fontsize=7, va="center")
# timeline
a2.set_xlim(-2, 50); a2.set_ylim(0, 3.4)
a2.spines["left"].set_visible(False); a2.set_yticks([])
a2.set_xlabel("Time after separation (min)")
a2.axvspan(0, t_sep, color=BAND, lw=0); a2.text(t_sep / 2, 3.05, f"separation timer {t_sep:.0f} min", ha="center", fontsize=7.5, color=BLUE)
a2.axvline(30, color=GREEN, lw=1.3); a2.text(29.5, 2.35, "CDS: deployables\nno earlier than 30 min", ha="right", fontsize=7, color=GREEN)
a2.axvline(45, color=RED, lw=1.3); a2.text(44.5, 1.45, "CDS: RF transmit no\nearlier than 45 min", ha="right", fontsize=7, color=RED)
a2.plot([31], [0.6], marker="v", color=ORANGE, ms=8); a2.text(32.6, 0.6, "EOSAT-1 UHF beacon ≈ 31 min\n(14 min early: V1-X16 deviation)", fontsize=7, color=ORANGE, va="center")
save(fig, "fig_v1_06_1_inhibits")
