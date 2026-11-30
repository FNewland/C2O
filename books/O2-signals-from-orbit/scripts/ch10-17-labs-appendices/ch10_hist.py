# Fig 10.2: energy-detector statistic under H0 and H1, N=64, per-sample SNR -3 dB, Pfa=0.01.
import numpy as np
from scipy import stats
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
N=64; snr=10**(-3/10); pfa=0.01; M=20000
rng=np.random.default_rng(10)
w=(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))/np.sqrt(2)      # sigma^2 = 1
ph=rng.uniform(0,2*np.pi,(M,1))
s=np.sqrt(snr)*np.exp(1j*(ph+rng.uniform(0,2*np.pi,(M,N))))           # constant-envelope, |s|^2 = snr
T0=2*np.sum(abs(w)**2,1)
w1=(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))/np.sqrt(2)
T1=2*np.sum(abs(s+w1)**2,1)
g=stats.chi2.isf(pfa,2*N); pd=stats.ncx2.sf(g,2*N,2*N*snr)
print(f"threshold {g:.2f}  Pfa sim {np.mean(T0>g):.4f}  Pd theory {pd:.3f} sim {np.mean(T1>g):.3f}")
x=np.linspace(60,330,600)
fig,ax=plt.subplots(figsize=(W,2.6))
bins=np.arange(60,330,3)
ax.hist(T0,bins,density=True,color=GREY,alpha=0.40,label="simulated, noise only (H0)")
ax.hist(T1,bins,density=True,color=MAG,alpha=0.30,label="simulated, signal + noise (H1)")
ax.plot(x,stats.chi2.pdf(x,2*N),color=INK,label=r"theory: $\chi^2_{2N}$")
ax.plot(x,stats.ncx2.pdf(x,2*N,2*N*snr),color=MAG,label=r"theory: noncentral $\chi^2_{2N}(\lambda)$")
xt=x[x>g]
ax.fill_between(xt,stats.chi2.pdf(xt,2*N),color=INK,alpha=0.55,lw=0)
ax.vlines(g,0,0.0275,color=TEAL,lw=1.3)
ax.text(g+4,0.0235,f"threshold\nPfa = {pfa:g}\nPd = {pd:.2f}",color=TEAL,fontsize=7.5,ha="left",va="center")
ax.set_xlim(60,330); ax.set_ylim(0,0.039)
ax.set_xlabel(r"test statistic $2T = 2\,\Sigma|x|^2/\sigma^2$   ($N$ = 64 complex samples)")
ax.set_ylabel("probability density")
ax.legend(loc="upper left",borderaxespad=0.1,ncol=2,columnspacing=1.0)
ax.set_title("Energy detector, per-sample SNR −3 dB")
fig.tight_layout(); save(fig,"ch10_hist")
