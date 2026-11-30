# Fig 10.7: C/N0 needed for Pd=0.9 at Pfa=1e-3 vs integration time, three detector bandwidths (exact chi-square, N = round(BT)).
import numpy as np
from scipy import stats, optimize
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
def req(B,T):
    N=max(1,round(B*T)); g=stats.chi2.isf(1e-3,2*N)
    return optimize.brentq(lambda c: stats.ncx2.sf(g,2*N,2*N*10**(c/10)/B)-0.9,0,80)
Ts=np.logspace(-3,0,120)
fig,ax=plt.subplots(figsize=(W,2.45))
for B,c in [(3e3,ORANGE),(12e3,TEAL),(48e3,MAG)]:
    ax.semilogx(Ts*1e3,[req(B,t) for t in Ts],color=c,label=f"B = {B/1e3:.0f} kHz")
    print(B, "at 89 ms:",round(req(B,0.089),2), "slope 1ms-1s per decade:",round((req(B,1)-req(B,1e-3))/3,2))
ax.axvline(89,color=GREY,ls=":",lw=0.8); ax.text(95,44.5,"89 ms burst",color=GREY,fontsize=7.5)
ax.set_xlabel("integration time T (ms, log scale)"); ax.set_ylabel("C/N0 for Pd = 0.9 (dB-Hz)")
ax.legend(loc="lower left",title="detector bandwidth",title_fontsize=7.5,borderaxespad=0.2)
fig.tight_layout(); save(fig,"ch10_tw_tradeoff")
