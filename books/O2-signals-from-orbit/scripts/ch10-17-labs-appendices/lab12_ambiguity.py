"""Lab 12 step 4: where a BPSK Costas loop settles against where it started. Regenerated for rev 4 (4.43 in).
Reproduces the lab's code exactly (rng seed 3, consumed first by the step-2 Gardner simulation), so the
printed counts match the text: 'locked at 0 deg from 90 starts, at 180 deg from 91'.
Change from rev 3: the initial phase error is wrapped into (-180, 180] deg (rev 3 plotted start - theta,
which ran from -220 to +140 deg on an axis ticked -180..180)."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup(**{"mathtext.default": "regular"})
def rrc(beta, sps, span=8):
    t = np.arange(-span*sps, span*sps + 1) / sps
    with np.errstate(divide='ignore', invalid='ignore'):
        h = ((np.sin(np.pi*t*(1-beta)) + 4*beta*t*np.cos(np.pi*t*(1+beta)))/(np.pi*t*(1 - (4*beta*t)**2)))
    h[t == 0] = 1 - beta + 4*beta/np.pi
    edge = np.isclose(np.abs(t), 1/(4*beta))
    h[edge] = beta/np.sqrt(2) * ((1 + 2/np.pi)*np.sin(np.pi/(4*beta)) + (1 - 2/np.pi)*np.cos(np.pi/(4*beta)))
    return h / np.sqrt(np.sum(h**2))
rng = np.random.default_rng(3)
sps, a = 4, rng.choice([-1.0, 1.0], 3000)
up = np.zeros(len(a)*sps); up[::sps] = a
tx = np.convolve(up, rrc(0.35, sps), 'same')
tx = np.interp(np.arange(len(tx) - 8) + 0.37*sps, np.arange(len(tx)), tx)
_ = tx + np.sqrt(1/(2*10**(10/10))) * rng.standard_normal(len(tx))   # consumes rng as the lab does
def costas(r, phi, bnt=0.02, zeta=0.7071):
    th = bnt / (zeta + 1/(4*zeta))
    k1 = 4*zeta*th / (1 + 2*zeta*th + th*th); k2 = 4*th*th / (1 + 2*zeta*th + th*th)
    integ = 0.0
    for rn in r:
        y = rn * np.exp(-1j*phi); e = np.sign(y.real) * y.imag
        integ += k2*e; phi += k1*e + integ
    return phi
a = rng.choice([-1.0, 1.0], 400); theta = 0.7
r = a*np.exp(1j*theta) + np.sqrt(1/10**(8/10)) * (rng.standard_normal(400) + 1j*rng.standard_normal(400)) / np.sqrt(2)
starts = np.linspace(-np.pi, np.pi, 181)
final = np.array([np.angle(np.exp(1j*(costas(r, s0) - theta))) for s0 in starts])
flipped = np.abs(final) > np.pi/2
print('locked at 0 deg from %d starts, at 180 deg from %d' % ((~flipped).sum(), flipped.sum()))
init = np.degrees(np.angle(np.exp(1j*(starts - theta))))
fin = np.degrees(final); fin[flipped] = np.abs(fin[flipped])     # show +/-180 as 180
fig, ax = plt.subplots(figsize=(W, 2.5))
ax.axvspan(-180, -90, color=MAG, alpha=0.07, lw=0); ax.axvspan(90, 180, color=MAG, alpha=0.07, lw=0)
ax.plot(init[~flipped], fin[~flipped], 'o', ms=2.2, color=TEAL, label="locks on the true phase")
ax.plot(init[flipped], fin[flipped], 'o', ms=2.2, color=MAG, label="locks 180° away (bits inverted)")
for v in (-90, 90): ax.axvline(v, color=INK, lw=0.6, ls=":")
ax.set_xlim(-180, 180); ax.set_ylim(-200, 200)
ax.set_xticks([-180, -90, 0, 90, 180]); ax.set_yticks([-180, -90, 0, 90, 180])
ax.set_xlabel("initial phase error of the loop (deg)"); ax.set_ylabel("error after 400 symbols (deg)")
ax.set_title("A BPSK Costas loop: 0° or 180°, set by where it starts")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, handletextpad=0.2, columnspacing=1.0, markerscale=1.6)
save(fig, "lab12_ambiguity")
