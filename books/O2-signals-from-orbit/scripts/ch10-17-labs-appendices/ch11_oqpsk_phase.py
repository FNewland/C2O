# Fig 11.6: |E[y^4]|/E[|y|^4] for symbol-spaced samples vs sampling phase; RRC 0.35 transmit filter only, 8 sps, noise-free.
import numpy as np
from rrc import rrc
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
sps=8; h=rrc(0.35,sps,8); rng=np.random.default_rng(0); Ns=40000
I=rng.choice([-1,1],Ns); Q=rng.choice([-1,1],Ns)
def up(a): u=np.zeros(Ns*sps); u[::sps]=a; return u
d=(len(h)-1)//2
xi=np.convolve(up(I),h)[d:d+Ns*sps]; xq=np.convolve(up(Q),h)[d:d+Ns*sps]
q=xi+1j*xq; o=xi+1j*np.roll(xq,sps//2)          # OQPSK: Q delayed half a symbol
r=lambda y:abs(np.mean(y**4))/np.mean(abs(y)**4)
rq=[r(q[200+p::sps][:-50]) for p in range(sps)]; ro=[r(o[200+p::sps][:-50]) for p in range(sps)]
print("QPSK",np.round(rq,2)); print("OQPSK",np.round(ro,2))
fig,ax=plt.subplots(figsize=(W,2.3))
ax.plot(range(sps),rq,"o-",color=TEAL,label="QPSK")
ax.plot(range(sps),ro,"s-",color=MAG,label="OQPSK (Q delayed half a symbol)")
ax.set_ylim(0,1); ax.set_xticks(range(sps))
ax.set_xlabel("sampling phase (eighths of a symbol; 0 = I-arm optimum)"); ax.set_ylabel("|E[y⁴]| / E[|y|⁴]")
ax.legend(loc="lower left",borderaxespad=0.2)
fig.tight_layout(); save(fig,"ch11_oqpsk_phase")
