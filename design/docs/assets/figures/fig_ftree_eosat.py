"""EOSat-3U function tree with allocations (Chapter 6 §6.5 worked example):
the mission-specific branch F-001 (orange) and the universal functions
F-010 … F-050 (blue, §6.1.3), each box tagged with the subsystem it is
allocated to. Drawn with the shared indented-tree helper (oer_diagram)."""
from pathlib import Path

from oer_style import apply_style, COLORS, save
from oer_diagram import new_canvas, draw_tree, tree_height

apply_style()
M, U = COLORS["accent_2"], COLORS["accent"]
items = [
    (0, "F-001", "Acquire multispectral imagery", None, M),
    (1, "F-002", "Point telescope at target area", "AOCS", M),
    (1, "F-003", "Expose detector and capture image frames", "Payload", M),
    (1, "F-004", "Compress and store image data", "OBC", M),
    (1, "F-005", "Downlink stored data to ground station", "Comms + AOCS", M),
    (0, "F-010", "Generate electrical power", "EPS", U),
    (1, "F-011", "Convert solar energy to electrical", "SA", U),
    (1, "F-012", "Store energy for eclipse", "Battery", U),
    (1, "F-013", "Regulate and distribute power", "EPS board", U),
    (0, "F-020", "Maintain thermal environment", "Thermal", U),
    (1, "F-021", "Reject waste heat from electronics", "Radiator", U),
    (1, "F-022", "Maintain battery temperature during eclipse", "Heater", U),
    (0, "F-030", "Survive launch environment", "Structure", U),
    (0, "F-040", "Communicate with ground for TTC", "Comms", U),
    (0, "F-050", "Dispose at end of life", "Propulsion/Ops", U),
]
H = tree_height(items)
fig, ax = new_canvas(H)
draw_tree(ax, items, H - 0.02)
save(fig, Path(__file__).stem, pad=0.04)
