"""Fig 10.3: EOSAT-1 wheel-mode attitude loop as implemented in AOCSBasicModel."""
from _s4style import plt, save, C
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(10.0, 3.8)); ax.set_axis_off(); ax.set_xlim(0, 19); ax.set_ylim(0, 7)
def box(x, y, w, h, txt, col=C["band"]):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=col, ec=C["ink"], lw=1))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8)
def arr(x0, y0, x1, y1, txt=None, dy=0.18):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="->", lw=1, color=C["ink"]))
    if txt: ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, txt, ha="center", fontsize=7.5)
box(0.2, 4.6, 2.4, 1.3, "Reference\n(LVLH nadir, sun,\ntarget, inertial)")
box(3.6, 4.6, 2.8, 1.3, "Rate-cap error\nsaturation\n$|\\delta\\theta|\\leq\\omega_{cap}\\zeta/\\omega_n$", C["band_2"])
box(7.4, 4.6, 2.4, 1.3, "Quaternion PD\n$K_p\\delta\\theta - K_d(\\hat\\omega-\\omega_r)$\n$+\\,\\omega_r\\times(I\\hat\\omega+h_w)$", C["band_2"])
box(10.8, 4.6, 3.0, 1.3, "Pseudo-inverse\nallocation, null-space\nbias, 2 mN m clamp")
box(14.8, 4.6, 2.8, 1.3, "Wheels\nmotor lag 0.05 s\nfriction")
box(14.8, 1.4, 3.6, 1.6, "Rigid body\n$I\\dot\\omega=\\tau-\\omega\\times(I\\omega+h_w)$\n+ disturbances")
box(9.6, 1.4, 3.4, 1.6, "Star tracker 1 or 4 Hz\ngyros, CSS, MAG\n(sensor models)")
box(5.4, 1.4, 2.8, 1.6, "MEKF6\n(attitude error,\ngyro bias)")
arr(2.6, 5.25, 3.6, 5.25, "$q_r,\\ \\omega_r$")
arr(6.4, 5.25, 7.4, 5.25)
arr(9.8, 5.25, 10.8, 5.25, "$\\tau_c$")
arr(13.8, 5.25, 14.8, 5.25)
arr(16.2, 4.6, 16.2, 3.0); ax.text(16.35, 3.7, "$-A\\dot h_w$", fontsize=7.5)
arr(14.8, 2.2, 13.0, 2.2, "$q,\\ \\omega$")
arr(9.6, 2.2, 8.2, 2.2); ax.text(8.9, 2.45, "meas.", fontsize=7.5, ha="center")
arr(5.4, 2.2, 4.9, 2.2); ax.plot([4.9, 4.9], [2.2, 4.6], color=C["ink"], lw=1)
ax.annotate("", (4.9, 4.6), (4.9, 4.5), arrowprops=dict(arrowstyle="->", lw=1))
ax.text(4.1, 3.3, "$\\hat q,\\ \\hat\\omega$\nheld over\nthe 1 s tick", fontsize=7.5, ha="center")
ax.text(9.5, 0.5, "Control evaluated every 0.5 s sub-step (RK4, h = 0.5 s); estimate updated once per 1 s model tick.",
        ha="center", fontsize=8, color=C["grey"])
save(fig, "fig_S4_10_3_loop")
