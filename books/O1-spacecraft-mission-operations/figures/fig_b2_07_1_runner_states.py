"""Figure 7.1 — States of a procedure runner (Chapter 7 §7.4.1). States and
transitions from the chapter's list; generic, consistent with the simulator's
procedure schema step types. Drawn from the text; no figure copied."""
from b2_common import *

NAME = "fig_b2_07_1_runner_states"
H = 4.70
fig, ax = canvas(H)
k = dict(face="white", edge=BLUE, lw=1.1)
S = {}
S["L"] = cbox(ax, 0.62, 4.30, "LOADED", minw=0.95, **k)
S["R"] = cbox(ax, 2.10, 4.30, "READY\n(preconditions met)", minw=1.30, **k)
S["E"] = cbox(ax, 2.10, 3.25, "EXECUTING\nSTEP", minw=1.30, face=BAND, edge=BLUE, lw=1.3)
S["A"] = cbox(ax, 2.10, 2.05, "AWAITING\nVERIFICATION", minw=1.30, face=BAND, edge=BLUE, lw=1.3)
S["B"] = cbox(ax, 4.30, 3.25, "BRANCH\n(telemetry test)", minw=1.30, **k)
S["Hd"] = cbox(ax, 4.30, 2.05, "HOLD\n(operator decision)", minw=1.30, face=SEV_Y, edge=GOLD, lw=1.1)
S["S"] = cbox(ax, 0.62, 2.65, "SUSPENDED\n(watchdog\nactive)", minw=0.95, face="white", edge=ORANGE, lw=1.1)
S["C"] = cbox(ax, 1.55, 0.45, "COMPLETED\nconfirmed / not confirmed", minw=1.80, face="#e6f2e6", edge=GREEN, lw=1.2)
S["X"] = cbox(ax, 4.30, 0.55, "ABORTED", minw=1.10, face="#eeeeee", edge=SEV_R_EDGE, lw=1.2)


def t(a, b, text, *, pos=None, ha="center", va="center", col=INK, rad=0.0, dashed=False):
    arrow(ax, a, b, color=col, lw=1.0, rad=rad, dashed=dashed)
    if text:
        px, py = pos if pos else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        label(ax, px, py, text, fs=FS_SMALL, ha=ha, va=va, color=col, bg="white", ls=1.0)


t(S["L"].R, S["R"].L, "")
t(S["R"].Bm, S["E"].T, "start", pos=(S["R"].cx + 0.06, (S["R"].b + S["E"].t) / 2), ha="left")
t((S["E"].cx - 0.25, S["E"].b), (S["A"].cx - 0.25, S["A"].t), "step sent",
  pos=(S["E"].cx - 0.31, (S["E"].b + S["A"].t) / 2), ha="right")
t((S["A"].cx + 0.25, S["A"].t), (S["E"].cx + 0.25, S["E"].b), "verification\npassed: next step",
  pos=(S["A"].cx + 0.31, (S["E"].b + S["A"].t) / 2), ha="left", col=GREEN)
t((S["A"].r, S["A"].cy), (S["Hd"].l, S["Hd"].cy), "timeout or\nfailure: IF NOT",
  pos=((S["A"].r + S["Hd"].l) / 2, S["A"].cy + 0.25), col=SEV_R_EDGE)
t((S["E"].r, S["E"].cy), (S["B"].l, S["B"].cy), "test step", pos=((S["E"].r + S["B"].l) / 2, S["E"].cy + 0.14))
t((S["B"].cx - 0.30, S["B"].t), (S["E"].r - 0.10, S["E"].t), "path chosen", rad=0.35,
  pos=(3.25, 3.78))
t((S["Hd"].l + 0.15, S["Hd"].t), (S["E"].r, S["E"].cy - 0.15), "GO: continue",
  pos=(3.85, 2.78), col=GREEN)
t((S["Hd"].cx, S["Hd"].b), (S["X"].cx, S["X"].t), "NO-GO: abort", pos=(S["Hd"].cx + 0.06,
  (S["Hd"].b + S["X"].t) / 2), ha="left", col=SEV_R_EDGE)
t((S["A"].cx, S["A"].b), (S["C"].cx + 0.35, S["C"].t), "last step:\nconfirmation test",
  pos=(S["A"].cx + 0.30, (S["A"].b + S["C"].t) / 2 + 0.05), ha="left")
t((S["E"].l, S["E"].cy), (S["S"].r - 0.10, S["S"].t), "watchdog\ntrigger", pos=(0.50, 3.48),
  col=ORANGE)
t((S["S"].r - 0.10, S["S"].b), (S["A"].l, S["A"].cy - 0.10), "resume", pos=(0.55, 1.95), col=ORANGE)
label(ax, S["X"].cx, S["X"].b - 0.06, "abort is possible from any state", fs=FS_SMALL, va="top",
      color=SEV_R_EDGE, italic=True)
save(fig, NAME)
