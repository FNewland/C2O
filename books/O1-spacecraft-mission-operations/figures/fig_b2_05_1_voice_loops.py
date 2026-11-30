"""Figure 5.1 — EOSAT-1 voice-loop map (Chapter 5 §5.2.3, Table 5.1).
Read from sim/configs/eosat1/voice/voice_loops.yaml (access and start keys).
Marker = highest right (filled: may talk; open: may monitor only); a square
around the marker = the key is on when the panel opens (solid square: talk,
dashed square: monitor). The ground-station column is the station role on the
TT&C loop only, as Table 5.1 states; the simulator's role-player keys on other
loops are training arrangements and are not drawn. Loop labels as Table 5.1."""
from b2_common import *

NAME = "fig_b2_05_1_voice_loops"
cfg = load_yaml("voice/voice_loops.yaml")
check_consoles()
cols = [("flight_director", "Flight\nDirector"), ("fdir_systems", "FDIR /\nSystems"),
        ("eps_tcs", "Power &\nThermal"), ("aocs", "Flight\nDyn.\n(AOCS)"), ("ttc", "TT&C"),
        ("payload_ops", "Payload\nOps"), ("propulsion", "Propul-\nsion"), ("station", "Ground\nstation")]
loop_label = {"fd": "FD loop", "ops_coord": "Ops coordination", "eps_tcs": "EPS / TCS",
              "aocs_fd": "AOCS / FDYN", "ttc": "TT&C", "payload": "Payload",
              "fdir_systems": "FDIR / Systems", "propulsion": "Propulsion", "instructor_sim": "Instructor / SIM"}
loops = cfg["loops"]
assert len(loops) == 9


ORDER = {"OFF": 0, "MON": 1, "TALK": 2}


def norm(v):
    return "OFF" if v in (False, None, "OFF") else v


def state(loop, key, which):
    if key == "station":                       # the station role (sim) on the TT&C loop only
        if loop["id"] != "ttc":
            return "OFF"
        key = "sim"
    acc = norm(loop["access"].get(key, loop["access"].get("default", "OFF")))
    if which == "access":
        return acc
    d = loop.get("start") or {}
    st = norm(d.get(key, d.get("default", "OFF")))
    return st if ORDER[st] <= ORDER[acc] else acc


H = 3.62
fig, ax = canvas(H)
x0, cw = 1.32, 0.49
y_head = H - 0.08
rh = 0.27
head_h = 0.52
for j, (_, n) in enumerate(cols):
    label(ax, x0 + (j + 0.5) * cw, y_head - head_h / 2, n, fs=FS_SMALL, ls=1.05)
ytop = y_head - head_h - 0.04
for i, lp in enumerate(loops):
    yc = ytop - (i + 0.5) * rh
    if i % 2 == 0:
        ax.add_patch(Rectangle((0.04, yc - rh / 2), x0 + len(cols) * cw - 0.04, rh, facecolor="#f3f5f8",
                               edgecolor="none", zorder=0.5))
    label(ax, 0.08, yc, loop_label[lp["id"]], fs=FS_SMALL, ha="left")
    if lp.get("instructor_only"):
        ax.add_patch(Rectangle((x0, yc - rh / 2 + 0.03), len(cols) * cw, rh - 0.06, facecolor="white",
                               edgecolor=GREY, hatch="////", lw=0.6, zorder=1))
        label(ax, x0 + len(cols) * cw / 2, yc, "training only: never routed to operating positions",
              fs=FS_SMALL, bg="white", z=6)
        continue
    for j, (key, _) in enumerate(cols):
        xc = x0 + (j + 0.5) * cw
        acc = state(lp, key, "access")
        st = state(lp, key, "start")
        if acc == "TALK":
            ax.add_patch(Circle((xc, yc), 0.055, facecolor=INK, edgecolor=INK, lw=0.9, zorder=3))
        elif acc == "MON":
            ax.add_patch(Circle((xc, yc), 0.055, facecolor="white", edgecolor=INK, lw=0.9, zorder=3))
        if st in ("TALK", "MON"):
            r = Rectangle((xc - 0.10, yc - 0.10), 0.20, 0.20, facecolor="none", edgecolor=ORANGE, lw=1.1,
                          linestyle="-" if st == "TALK" else (0, (2, 1.5)), zorder=3.5)
            r._no_contain = True
            ax.add_patch(r)
ybot = ytop - len(loops) * rh
# legend
ly = ybot - 0.20
ax.add_patch(Circle((0.14, ly), 0.055, facecolor=INK, edgecolor=INK, zorder=3))
label(ax, 0.24, ly, "may talk", fs=FS_SMALL, ha="left")
ax.add_patch(Circle((0.98, ly), 0.055, facecolor="white", edgecolor=INK, zorder=3))
label(ax, 1.08, ly, "monitor only", fs=FS_SMALL, ha="left")
r = Rectangle((2.00, ly - 0.09), 0.18, 0.18, facecolor="none", edgecolor=ORANGE, lw=1.1, zorder=3)
ax.add_patch(r)
label(ax, 2.24, ly, "opens talking", fs=FS_SMALL, ha="left")
r = Rectangle((3.25, ly - 0.09), 0.18, 0.18, facecolor="none", edgecolor=ORANGE, lw=1.1,
              linestyle=(0, (2, 1.5)), zorder=3)
ax.add_patch(r)
label(ax, 3.49, ly, "opens monitoring", fs=FS_SMALL, ha="left")
label(ax, 0.08, ly - 0.22, "Ground station: the station's voice on the TT&C loop only (Table 5.1).",
      fs=FS_SMALL, ha="left", color=GREY, italic=True)
save(fig, NAME)
