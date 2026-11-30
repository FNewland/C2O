"""Generate three cover-art concepts for 'Signals from Orbit'.
Front cover, KDP 6.14 x 9.21 in trim + 0.125 in bleed = 6.39 x 9.46 in, 300 dpi.
Layout follows the reference book's cover: full-bleed image, large Montserrat Bold
title, Montserrat Regular subtitle, author block right-aligned lower down."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DPI = 300
W, H = int(6.39 * DPI), int(9.46 * DPI)          # 1917 x 2838
BLEED = int(0.125 * DPI)
rng = np.random.default_rng(7)
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
TITLE, SUB = "SIGNALS\nFROM ORBIT", "RF signal processing for\nsatellite ground stations"
AUTHOR = "Franz Newland"


def font(size, weight):
    f = ImageFont.truetype(MONT, size)
    f.set_variation_by_name(weight)
    return f


def text_block(img, dark_text=False, title_y=0.13, author_y=0.86):
    d = ImageDraw.Draw(img)
    col = (34, 34, 34) if dark_text else (255, 255, 255)
    sub = (85, 85, 85) if dark_text else (225, 230, 240)
    x = BLEED + int(0.45 * DPI)
    y = int(title_y * H)
    ft = font(205, "Bold")
    d.multiline_text((x, y), TITLE, font=ft, fill=col, spacing=10)
    bb = d.multiline_textbbox((x, y), TITLE, font=ft, spacing=10)
    fs = font(78, "Regular")
    d.multiline_text((x, bb[3] + 60), SUB, font=fs, fill=sub, spacing=14)
    fa = font(92, "Regular")
    aw = d.textlength(AUTHOR, font=fa)
    d.text((W - BLEED - int(0.45 * DPI) - aw, int(author_y * H)), AUTHOR, font=fa, fill=col)
    return img


def fig_to_img(fig):
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba())[..., :3]
    plt.close(fig)
    return Image.fromarray(a).resize((W, H), Image.LANCZOS)


def new_fig(bg):
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    return fig, ax


# ---------------- A: waterfall of a LEO pass (Doppler S-curve) ----------------
def leo_doppler(t, f0=437.25e6, h=550e3, tca=0.0, dmin=600e3):
    """Range-rate for a straight-line approximation of a pass: r(t)=sqrt(dmin^2+(v t)^2)."""
    v = 7.6e3 * 0.88               # ground-relative speed, roughly
    tt = t - tca
    rdot = v * v * tt / np.sqrt(dmin**2 + (v * tt) ** 2)
    return -f0 * rdot / 3e8        # Hz; positive while approaching


def cover_waterfall():
    nt, nf = 1400, 900
    t = np.linspace(-420, 420, nt)                     # seconds, top = start of pass
    f = np.linspace(-44e3, 16e3, nf)                    # Hz around centre
    P = rng.exponential(1.0, (nt, nf))                  # noise power, chi-square 2 dof
    P *= 1 + 0.25 * np.sin(f / 2.3e3)[None, :] ** 2     # gentle passband ripple
    fd = leo_doppler(t)
    elev = np.exp(-(t / 260) ** 2)                      # stronger near closest approach
    snr = 1.5 + 22 * elev
    P += snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None]) / 380) ** 2)
    P += 0.6 * snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None] - 4.8e3) / 1400) ** 2) * (rng.random((nt, 1)) > 0.55)
    # a fixed local interferer (straight vertical line) for honesty
    P += 3.0 * np.exp(-0.5 * ((f[None, :] - 12.5e3) / 120) ** 2)
    img = 10 * np.log10(P)
    fig, ax = new_fig("#05060f")
    ax.imshow(img, aspect="auto", cmap="magma", vmin=-2, vmax=15, interpolation="bilinear")
    out = fig_to_img(fig)
    shade = Image.new("L", (W, H))
    g = np.clip(np.concatenate([np.linspace(235, 0, H // 3), np.zeros(H - H // 3 - H // 5), np.linspace(0, 170, H // 5)]), 0, 255)
    shade = Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8))
    out = Image.composite(Image.new("RGB", (W, H), (5, 6, 15)), out, shade)
    return text_block(out)


# ---------------- B: ground dish tracking a satellite under orbit arcs ----------------
def dish(ax, base, el_deg, D=0.34, colour="#161b33"):
    """Prime-focus parabolic dish drawn in data coordinates (x right, y up).
    The boresight points at elevation el_deg above the horizon, toward +x.
    The concave face of the reflector opens toward the satellite; the feed sits
    on the boresight at the focus, held by struts; the pedestal is vertical."""
    bx, by = base
    ped_h = 0.19
    ax.add_patch(Polygon([[bx - 0.025, by], [bx + 0.025, by], [bx + 0.012, by + ped_h], [bx - 0.012, by + ped_h]], color=colour, zorder=5))
    pivot = np.array([bx, by + ped_h])
    F = 0.42 * D                                   # f/D = 0.42
    u = np.linspace(-D / 2, D / 2, 80)             # across the aperture
    w = u**2 / (4 * F)                              # depth along axis, vertex at 0
    a = np.radians(el_deg)
    axis = np.array([np.cos(a), np.sin(a)])         # boresight (toward satellite)
    perp = np.array([-np.sin(a), np.cos(a)])
    vertex = pivot + axis * 0.01
    rim = vertex[None, :] + np.outer(u, perp) + np.outer(w, axis)
    back = vertex[None, :] + np.outer(u[::-1], perp) + np.outer(w[::-1] * 0.55 - 0.012, axis)
    ax.add_patch(Polygon(np.vstack([rim, back]), color=colour, zorder=6))
    ax.plot(rim[:,0], rim[:,1], color='#c9a86a', lw=1.6, alpha=0.8, zorder=7)
    focus = vertex + axis * F
    for end in (rim[0], rim[-1]):
        ax.plot([end[0], focus[0]], [end[1], focus[1]], color=colour, lw=2.2, zorder=6)
    ax.add_patch(Circle(focus, 0.008, color=colour, zorder=7))
    return focus, axis


def cover_dish():
    fig, ax = new_fig("#070a1c")
    ax.set_xlim(0, 1); ax.set_ylim(0, H / W)
    ymax = H / W
    yy = np.linspace(0, 1, 512)[:, None]
    sky = np.dstack([0.03 + 0.10 * (1 - yy) ** 3, 0.04 + 0.12 * (1 - yy) ** 3, 0.11 + 0.20 * (1 - yy) ** 2.5])
    ax.imshow(np.repeat(sky, 4, 1), extent=[0, 1, 0, ymax], origin="upper", zorder=0, aspect="auto")
    n = 900
    sx, sy = rng.random(n), rng.random(n) * ymax
    ax.scatter(sx, sy, s=rng.exponential(0.6, n), c="white", alpha=np.clip(rng.random(n), .2, .9), lw=0, zorder=1)
    # orbit arcs: projected passes across the sky dome (ellipse segments)
    cx, cy = 0.5, 0.16
    sat_xy = None
    for k, (rx, ry, tilt, al) in enumerate([(0.78, 0.80, -10, .38), (0.80, 0.70, 12, .28), (1.15, 1.05, 30, .22), (0.62, 0.50, -35, .25)]):
        th = np.linspace(np.radians(15), np.radians(165), 400)
        x, y = rx * np.cos(th), ry * np.sin(th)
        c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
        X, Y = cx + c * x - s * y, cy + s * x + c * y
        ax.plot(X, Y, color="#9fc4ff", lw=1.1, alpha=al, zorder=2)
        if k == 0:
            i = int(np.argmin(np.abs(X - 0.80) + 10 * (Y < 0.6)))
            sat_xy = np.array([X[i], Y[i]])
    # horizon / ground
    gx = np.linspace(0, 1, 200)
    ground = 0.10 + 0.012 * np.sin(gx * 9) + 0.008 * np.sin(gx * 23 + 1)
    ax.fill_between(gx, 0, ground, color="#0b0d18", zorder=4)
    base = np.array([0.26, float(np.interp(0.30, gx, ground)) - 0.004])
    # aim the dish at the satellite: geometry first, then the beam from the actual feed
    pivot = base + np.array([0, 0.19])
    el = np.degrees(np.arctan2(sat_xy[1] - pivot[1], sat_xy[0] - pivot[0]))
    focus, axis = dish(ax, base, el)
    # the beam: a narrow cone from the dish toward the satellite
    d = sat_xy - focus
    L = np.hypot(*d); u = d / L; p = np.array([-u[1], u[0]])
    for wdt, al in [(0.06, .05), (0.035, .07), (0.015, .10)]:
        ax.add_patch(Polygon([focus + p * 0.012, focus - p * 0.012, sat_xy - p * wdt * 0.15, sat_xy + p * wdt * 0.15], color="#ffd27a", alpha=al, lw=0, zorder=3))
    # satellite: small body + two solar panels, panels perpendicular to the orbit arc direction
    ax.add_patch(Circle(sat_xy, 0.03, color="#ffe3a3", alpha=0.18, zorder=3))
    sb = 0.011
    ax.add_patch(Polygon(sat_xy + np.array([[-sb, -sb], [sb, -sb], [sb, sb], [-sb, sb]]), color="#e9ecf4", zorder=8))
    for sgn in (-1, 1):
        q = sat_xy + np.array([sgn * 0.015, 0])
        ax.add_patch(Polygon(q + np.array([[0, -0.009], [sgn * 0.045, -0.009], [sgn * 0.045, 0.009], [0, 0.009]]), color="#4d7cc9", zorder=8))
    out = fig_to_img(fig)
    print(f"dish elevation {el:.1f} deg; satellite at {sat_xy}; focus {focus}")
    return text_block(out, title_y=0.11, author_y=0.93)


# ---------------- C: constellation diagram as a starfield ----------------
def cover_constellation():
    fig, ax = new_fig("#040814")
    ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.9 * H / W, 1.9 * H / W)
    # 16-APSK (4+12) as used in DVB-S2, ring ratio 2.7
    r1, r2 = 0.42, 0.42 * 2.7
    pts = [r1 * np.exp(1j * (np.pi / 4 + k * np.pi / 2)) for k in range(4)]
    pts += [r2 * np.exp(1j * (np.pi / 12 + k * np.pi / 6)) for k in range(12)]
    pts = np.array(pts) * np.exp(1j * 0.18) - 0.35j
    n = 2600
    for p in pts:
        z = p + (rng.normal(0, 0.075, n) + 1j * rng.normal(0, 0.075, n))
        ax.scatter(z.real, z.imag, s=0.6, c="#8fb8ff", alpha=0.35, lw=0)
        ax.scatter([p.real], [p.imag], s=22, c="white", alpha=0.95, lw=0)
        ax.scatter([p.real], [p.imag], s=260, c="#a8c8ff", alpha=0.10, lw=0)
    # a slow phase spiral: the carrier not yet locked
    th = np.linspace(0, 7 * np.pi, 2500)
    rr = r2 * (1 - th / (9 * np.pi))
    ax.plot(rr * np.cos(th + 0.18), rr * np.sin(th + 0.18) - 0.35, color="#ffb86b", lw=0.6, alpha=0.35)
    for r in (r1, r2):
        tt = np.linspace(0, 2 * np.pi, 400)
        ax.plot(r * np.cos(tt), r * np.sin(tt) - 0.35, color="#6f8fc0", lw=0.5, alpha=0.25, ls=(0, (2, 4)))
    m = 1500
    ax.scatter(rng.uniform(-1.9, 1.9, m), rng.uniform(-2.8, 2.8, m), s=rng.exponential(0.25, m), c="white", alpha=0.5, lw=0)
    out = fig_to_img(fig)
    return text_block(out, title_y=0.08, author_y=0.92)


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    for name, fn in [("A_waterfall", cover_waterfall), ("B_dish", cover_dish), ("C_constellation", cover_constellation)]:
        im = fn()
        im.save(f"out/cover_{name}.png", dpi=(DPI, DPI))
        im.resize((W // 4, H // 4), Image.LANCZOS).save(f"out/thumb_{name}.png")
    print("done")
