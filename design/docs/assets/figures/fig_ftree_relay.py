"""Mission branch of a communications-relay function tree, store-and-forward or
bent-pipe (Chapter 6 §6.2.2). Drawn with the shared indented-tree helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, draw_tree, tree_height

apply_style()
C = COLORS["accent_4"]
items = [
    (0, "F-001", "Relay communications between users", None, C),
    (1, "F-002", "Receive uplink signal from user terminal", None, C),
    (1, "F-003", "Process and route data (store-and-forward or bent-pipe)", None, C),
    (1, "F-004", "Transmit downlink signal to destination terminal or gateway", None, C),
]
H = tree_height(items)
fig, ax = new_canvas(H)
draw_tree(ax, items, H - 0.02)
save(fig, Path(__file__).stem, pad=0.04)
