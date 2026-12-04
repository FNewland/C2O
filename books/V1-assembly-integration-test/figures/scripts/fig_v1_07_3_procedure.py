"""Fig 7.3 The COM-001 commissioning card rendered as an AIT procedure listing (canonical runner steps plus derived
tlm_check steps). Data: analysis/out_v1b/com001_ait.json written by analysis/ch07_egse.py."""
import json
import matplotlib.pyplot as plt
from _v1b_style import apply, save, ANALYSIS, INK, BLUE, ORANGE, GREEN, GREY
apply()
d = json.loads((ANALYSIS / "out_v1b" / "com001_ait.json").read_text())
lines = []
checks = {}
for c in d["tlm_checks"]:
    checks.setdefault(c["step"], []).append(c)
# re-attach checks after the go/no-go of each COM step (go/no-go count == step count)
step = 0
for s in d["steps"]:
    if s["type"] == "command":
        lines.append(("CMD", s["mnemonic"], BLUE))
    elif s["type"] == "go_nogo":
        step += 1
        for c in checks.get(step, []):
            lines.append(("CHK", f"{c['parameter']} {c['condition']} {c['value']:g}  (timeout {c['timeout_s']} s)", GREEN))
        lines.append(("GO?", s["label"], ORANGE))
fig, ax = plt.subplots(figsize=(7.2, 0.21 * len(lines) + 0.6)); ax.axis("off")
ax.set_xlim(0, 1); ax.set_ylim(-len(lines) - 0.5, 1)
ax.text(0.0, 0.4, f"{d['id']} (derived from {d['derived_from']})", fontsize=8.5, weight="bold")
for i, (k, t, c) in enumerate(lines, 1):
    ax.text(0.0, -i, f"{i:2d}", fontsize=7, color=GREY, family="DejaVu Sans Mono")
    ax.text(0.05, -i, k, fontsize=7, color=c, weight="bold", family="DejaVu Sans Mono")
    ax.text(0.13, -i, t, fontsize=7, family="DejaVu Sans Mono")
save(fig, "fig_v1_07_3_procedure")
