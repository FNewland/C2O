"""Export-control classification of a component (Chapter 13 §13.4.2): USML
first (ITAR), then the Commerce Control List (EAR); an item subject to the EAR
but on no CCL entry is EAR99. Drawn with the shared flow helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, flow_cascade, cascade_height

apply_style()
start = "Component to classify"
steps = [
    ("Is the component on the\nUS Munitions List (USML)?",
     "ITAR-controlled",
     "a DSP-5 licence is needed\nfor export; USML categories:\nIV launch vehicles,\nXI military electronics,\nXV spacecraft systems",
     COLORS["accent_2"]),
    ("Check the Commerce Control List\n(CCL): is it classified under an\nECCN, e.g. 9A515 (spacecraft)\nor 5A002 (encryption)?",
     "EAR-controlled", "may need a BIS licence", COLORS["accent_5"]),
]
last = ("EAR99 (likely)", "no licence required for\nmost destinations", COLORS["accent_3"])
H = cascade_height(start, steps, last)
fig, ax = new_canvas(H)
flow_cascade(ax, H - 0.02, start, steps, last)
save(fig, Path(__file__).stem, pad=0.04)
