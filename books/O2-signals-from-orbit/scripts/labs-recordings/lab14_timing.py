"""Lab 14 figure: left, the z^2 line pair of the burst at 102.3344 s; right, channel-bit errors in the frame at each of
48 timing offsets (green = 0) and the timing metric mean|f|. Runs the code of chapters/lab14.tex steps 1-5,
extracted from the .tex at run time, with only two edits: the private plt.style.use(...) line is dropped and REC
points at the recording. Writes the lab's three files into SR3_TMP/l14v."""
import os, re
from sr3_common import *
tex = open("chapters/lab14.tex").read()
code = "\n".join(re.findall(r"\\begin\{codeblock\}\n(.*?)\\end\{codeblock\}", tex, re.S)[:6])
code = re.sub(r"^plt\.style\.use.*$", "", code, flags=re.M)
code = re.sub(r"^REC = .*$", 'REC = "%s/tmicrosat2_chan100k.cf32"' % REC, code, flags=re.M)
wd = os.path.join(os.environ.get("SR3_TMP", "build/script_cache"), "l14v"); os.makedirs(wd, exist_ok=True); os.chdir(wd)
G = {"__name__": "lab14"}; exec(compile(code, "lab14_burst_to_bits", "exec"), G)
apply_style()
Y, f, lo, hi, fc, offs, errs, metric, o_best = (G[k] for k in ("Y", "f", "lo", "hi", "fc", "offs", "errs", "metric", "o_best"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.7), layout="constrained")
o = np.argsort(f); fs_, Ys = f[o], Y[o]
m = np.abs(fs_) < 15000
# max-pool to ~1500 points so the plot shows the peaks honestly
fm, Ym = fs_[m], Ys[m]; nb = len(fm)//1500
Yp = Ym[:nb*1500].reshape(1500, nb).max(1); fp = fm[:nb*1500].reshape(1500, nb).mean(1)
a1.plot(fp/1e3, 10*np.log10(Yp/Ym.max()), color=TEAL, lw=0.5)
a1.annotate("", xy=(lo/1e3, 4), xytext=(hi/1e3, 4), arrowprops=dict(arrowstyle="<->", color=MAG, lw=0.8, shrinkA=0, shrinkB=0))
a1.text(0.5*(lo+hi)/1e3, 5.5, f"{hi-lo:.0f} Hz", ha="center", va="bottom", fontsize=7.5, color=MAG)
a1.set_xlim(-15, 15); a1.set_ylim(-45, 13); a1.set_yticks([-40, -30, -20, -10, 0])
a1.set_xlabel("frequency of $z^2$ (kHz)"); a1.set_ylabel("dB re peak")
a1.set_title(f"Step 2: $f_c$ = {fc:.0f} Hz".replace("-", "−"), fontsize=8)
step = offs[1]-offs[0]
nz = errs > 0
a2.bar(offs[nz], errs[nz], width=step*0.85, color=ORANGE, label="channel-bit errors")
a2.plot(offs[~nz], np.full((~nz).sum(), 0.7), "s", ms=3.2, color=COLORS["accent_3"], label="no errors")
a2.set_yscale("log"); a2.set_ylim(0.5, 400)
a2.set_xlabel("timing offset (samples)"); a2.set_ylabel("errors in the frame")
a2.set_title("Steps 4–5: errors and timing metric", fontsize=8)
b2 = a2.twinx(); b2.spines["right"].set_visible(True); b2.grid(False)
b2.plot(offs, metric, color=TEAL, lw=1.1, label="metric mean|f|")
b2.axvline(o_best, color=TEAL, lw=0.8, ls=":")
b2.set_ylabel("timing metric mean|f| (Hz)", color=TEAL, fontsize=7.5); b2.tick_params(axis="y", colors=TEAL, labelsize=7)
h1, l1 = a2.get_legend_handles_labels(); h2, l2 = b2.get_legend_handles_labels()
fig.legend(h1+h2, l1+l2, loc="outside lower right", fontsize=7, handlelength=1.2, ncol=3, columnspacing=1.0)
print("metric peak %.2f; error-free offsets %s; errors at peak %d" % (o_best, offs[~nz].round(2).tolist(), errs[np.argmax(metric)]))
save(fig, "lab14_timing")
