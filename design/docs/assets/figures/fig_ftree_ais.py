"""Mission branch of a passive AIS/IoT-receiver function tree (Chapter 6 §6.2.3).
Drawn with the shared indented-tree helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, draw_tree, tree_height

apply_style()
C = COLORS["accent_6"]
items = [
    (0, "F-001", "Receive and process signals of interest", None, C),
    (1, "F-002", "Receive AIS/IoT signals (passive — no uplink transmission)", None, C),
    (1, "F-003", "Decode and validate messages", None, C),
    (1, "F-004", "Store processed data onboard", None, C),
    (1, "F-005", "Downlink to ground for distribution", None, C),
]
H = tree_height(items)
fig, ax = new_canvas(H)
draw_tree(ax, items, H - 0.02)
save(fig, Path(__file__).stem, pad=0.04)
