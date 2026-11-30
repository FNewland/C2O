"""Lab 13 step 4: confusion matrices of the four-class feature tree at Es/N0 = 12, 4, 0 dB.
Regenerated for rev 4 (4.43 in, DejaVu Sans, book palette). Code is the lab's own, run in the same order
(rng seed 7; step 2's 100 frames per class at 10 dB are drawn first, as in scripts/lab13_classify.py), so the
printed accuracies are reproduced exactly if numpy's generator matches. Check the printed lines below."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup(**{"mathtext.default": "regular"})
rng = np.random.default_rng(7)
SPS = 8
def rrc(beta, sps, span=8):
    t = np.arange(-span * sps, span * sps + 1) / sps
    with np.errstate(divide="ignore", invalid="ignore"):
        h = (np.sin(np.pi * t * (1 - beta)) + 4 * beta * t * np.cos(np.pi * t * (1 + beta))) / (np.pi * t * (1 - (4 * beta * t) ** 2))
    h[t == 0] = 1 - beta + 4 * beta / np.pi
    k = np.isclose(np.abs(t), 1 / (4 * beta))
    h[k] = beta / np.sqrt(2) * ((1 + 2 / np.pi) * np.sin(np.pi / (4 * beta)) + (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta)))
    return h / np.sqrt(np.sum(h ** 2))
H = rrc(0.35, SPS)
def modulate(kind, nsym):
    if kind in ("BPSK", "QPSK"):
        a = rng.choice([-1.0, 1.0], nsym).astype(complex)
        if kind == "QPSK":
            a = (a + 1j * rng.choice([-1.0, 1.0], nsym)) / np.sqrt(2)
        up = np.zeros(nsym * SPS, complex); up[::SPS] = a
        x = np.convolve(up, H)[len(H) // 2: len(H) // 2 + len(up)]
    else:
        h, bt = (0.5, 0.3) if kind == "GMSK" else (1.0, None)
        f = np.repeat(rng.choice([-1.0, 1.0], nsym), SPS)
        if bt:
            t = (np.arange(-2 * SPS, 2 * SPS) + 0.5) / SPS
            s = np.sqrt(np.log(2)) / (2 * np.pi * bt)
            g = np.exp(-t ** 2 / (2 * s ** 2))
            f = np.convolve(f, g / g.sum(), "same")
        x = np.exp(1j * np.pi * h * np.cumsum(f) / SPS)
    return x / np.sqrt(np.mean(np.abs(x) ** 2))
def noisy(x, esn0_db):
    n = (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x))) / np.sqrt(2)
    return x + np.sqrt(SPS / 10 ** (esn0_db / 10)) * n
def chan_filter(x, cut=0.75):
    X = np.fft.fft(x); X[np.abs(np.fft.fftfreq(len(x))) > cut / SPS] = 0
    return np.fft.ifft(X)
def features(y, N):
    a2 = np.abs(y) ** 2
    S = max(a2.mean() - N, 1e-3 * a2.mean())
    c20 = np.mean(y ** 2)
    c42 = np.mean(a2 ** 2) - abs(c20) ** 2 - 2 * a2.mean() ** 2
    ifq = np.angle(y[1:] * np.conj(y[:-1])) * SPS / (2 * np.pi)
    return dict(c20=abs(c20) / S, c42=c42 / S ** 2, ifstd=np.std(ifq))
def noise_power(esn0_db):
    return np.mean(np.abs(chan_filter(noisy(np.zeros(8192, complex), esn0_db))) ** 2)
CLASSES = ["BPSK", "QPSK", "GMSK", "2FSK"]
def frame_features(kind, esn0_db, nsym=256):
    return features(chan_filter(noisy(modulate(kind, nsym), esn0_db)), noise_power(esn0_db))
for k in CLASSES:                       # step 2, consumes the generator exactly as the lab script does
    F = [frame_features(k, 10) for _ in range(100)]
    print(f"  {k:5s}", "  ".join(f"{q} {np.mean([f[q] for f in F]):6.3f} ± {np.std([f[q] for f in F]):.3f}" for q in F[0]))
def tree(f):
    if f["c20"] > 0.5: return "BPSK"
    if f["c42"] < -0.87: return "GMSK" if f["ifstd"] < 0.42 else "2FSK"
    return "QPSK"
def confusion(esn0_db, n=200):
    M = np.zeros((4, 4))
    for i, k in enumerate(CLASSES):
        for _ in range(n):
            M[i, CLASSES.index(tree(frame_features(k, esn0_db)))] += 1
    return M / n
cmap = LinearSegmentedColormap.from_list("bk", ["#FFFFFF", "#c9d8e8", TEAL, "#0f2a43"])   # white -> series accent (deep blue) -> darker blue
fig, axs = plt.subplots(1, 3, figsize=(W, 1.95), sharey=True)
for ax, e in zip(axs, (12, 4, 0)):
    M = confusion(e)
    print(f"step 4: Es/N0 {e:2d} dB  accuracy {np.trace(M) / 4:.3f}\n", np.round(M, 2))
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1)
    for i in range(4):
        for j in range(4):
            if M[i, j] >= 0.005:
                ax.text(j, i, f"{M[i, j]:.2f}".lstrip("0") if M[i,j] < 1 else "1", ha="center", va="center", fontsize=7,
                        color="white" if M[i, j] > .55 else INK)
    ax.set_xticks(range(4)); ax.set_xticklabels(["BPSK", "QPSK", "GMSK", "2FSK"], fontsize=7, rotation=90)
    ax.set_yticks(range(4)); ax.set_yticklabels(CLASSES, fontsize=7)
    ax.set_title(f"{e} dB: acc. {np.trace(M) / 4:.2f}", fontsize=8, fontweight="bold"); ax.grid(False)
    ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(True); s.set_linewidth(0.5)
axs[0].set_ylabel("true class"); axs[1].set_xlabel("predicted class")
fig.subplots_adjust(wspace=0.08)
save(fig, "lab13_confusion")
