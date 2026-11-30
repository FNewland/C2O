"""Figure 10.2 — Ground-versus-spacecraft triage for a silent pass (Chapter 10
§10.5.2). Logic of cards CTG-019 (no telemetry) and CTG-020 (ground station
failure) and Table 10.4; the 300 s transmitter hold from simulation.yaml
ttc.auto_tx_hold_s; escalation to EMG-004. Drawn from the text."""
from b2_common import *

NAME = "fig_b2_10_2_silent_pass_triage"
hold = int(load_yaml("simulation.yaml")["ttc"]["auto_tx_hold_s"])
H = 5.85
fig, ax = canvas(H)
qx, ox = 1.52, 4.12
qw = 2.75
S = cbox(ax, qx, 5.55, "No lock at the predicted AOS,\nor signal lost mid-pass", face=INK, edge=INK, color="white",
         w=qw)
qs = [("Q1  Station healthy, pointing on a current\nprediction, configured for the expected\nspacecraft mode?",
       "No", "Fix the ground or switch\nstation (CTG-020)", "Yes"),
      ("Q2  Does any other station or a\nvolunteer receiver hear the spacecraft?", "Yes",
       "Ground fault at the\nfirst station", "No"),
      ("Q3  Was the last telemetry nominal\n(bus voltage, transmitter line, PA,\nmode)?", "No",
       "Spacecraft contingency:\nCTG-019 spacecraft branch;\npower or safe-mode cards", "Yes"),
      (f"Q4  Blind command to key the\ntransmitter ({hold} s hold) and a\nconnection test: any response?", "Yes",
       "Recovered: investigate\nthe cause", "No")]
ys = [4.55, 3.55, 2.55, 1.55]
prev = S
for (q, side, out, down), y in zip(qs, ys):
    b_ = cbox(ax, qx, y, q, face=BAND, edge=BLUE, w=qw)
    arrow(ax, prev.Bm, b_.T, color=INK, lw=1.0)
    if prev is not S:
        label(ax, qx + 0.06, (prev.b + b_.t) / 2, prev_down, fs=FS_SMALL, ha="left", color=GREY, italic=True)
    col = GREEN if "Recovered" in out else (SEV_R_EDGE if "Spacecraft" in out else BLUE)
    o = cbox(ax, ox + 0.05, y, out, face="white", edge=col, w=1.95)
    arrow(ax, b_.R, o.L, color=col, lw=1.0)
    label(ax, (b_.r + o.l) / 2, y + 0.05, side, fs=FS_SMALL, va="bottom", color=GREY, italic=True)
    prev, prev_down = b_, down
E = cbox(ax, qx, 0.45, "Continue the CTG-019 walk (PA, antenna,\nredundant transponder); at the end of\n"
         "the pass escalate: EMG-004 if contact is not restored", face="white", edge=SEV_R_EDGE, w=qw + 0.18)
arrow(ax, prev.Bm, E.T, color=INK, lw=1.0)
label(ax, qx + 0.06, (prev.b + E.t) / 2, prev_down, fs=FS_SMALL, ha="left", color=GREY, italic=True)
label(ax, ox, 0.45, "Ground first; then the\nleast intrusive command", fs=FS_SMALL, italic=True, color=GREY)
save(fig, NAME)
