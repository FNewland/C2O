"""Mission branch of an Earth-observation (optical/SAR) function tree
(Chapter 6 §6.2.1). Drawn with the shared indented-tree helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, draw_tree, tree_height

apply_style()
C = COLORS["accent_2"]
items = [
    (0, "F-001", "Acquire imagery of target area", None, C),
    (1, "F-002", "Point instrument at target", None, C),
    (1, "F-003", "Capture image data (expose detector / SAR pulse)", None, C),
    (1, "F-004", "Store acquired data onboard", None, C),
    (1, "F-005", "Downlink data to ground station", None, C),
]
H = tree_height(items)
fig, ax = new_canvas(H)
draw_tree(ax, items, H - 0.02)
save(fig, Path(__file__).stem, pad=0.04)
