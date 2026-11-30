"""Make / buy / reuse / modify decision cascade (Chapter 13 §13.1.1): three
yes/no questions asked in order for each subsystem or component; the first
"yes" fixes the procurement strategy, three "no"s lead to MAKE.
Drawn with the shared flow helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, flow_cascade, cascade_height

apply_style()
start = "For each subsystem or component"
steps = [
    ("1. Does a COTS product exist\nthat meets the requirements?",
     "BUY", "lowest risk,\nfastest schedule", COLORS["accent_3"]),
    ("2. Does flight-proven hardware\nfrom a previous mission exist?",
     "REUSE", "low risk; may need\ndelta-qualification", COLORS["accent_6"]),
    ("3. Can the requirement be met by\nmodifying existing hardware?",
     "MODIFY", "moderate risk,\nmoderate schedule", COLORS["accent_5"]),
]
last = ("MAKE", "highest risk, longest schedule,\nmost expensive", COLORS["accent_2"])
H = cascade_height(start, steps, last)
fig, ax = new_canvas(H)
flow_cascade(ax, H - 0.02, start, steps, last)
save(fig, Path(__file__).stem, pad=0.04)
