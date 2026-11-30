# Fig 10.6 (worked example 10.1): Pd of one 89 ms burst, B = 12 kHz, Pfa = 1e-3 per cell; theory, Gaussian approx, simulation.
import numpy as np
from scipy import stats, optimize
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
B=12000.; T=0.089; N=round(B*T); pfa=1e-3
g=stats.chi2.isf(pfa,2*N)
c=np.linspace(29,38,300)
pd=lambda cn: stats.ncx2.sf(g,2*N,2*N*10**(cn/10)/B)
pdg=lambda cn: stats.norm.sf(stats.norm.isf(pfa)-10**(cn/10)*np.sqrt(T/B))
c90=optimize.brentq(lambda v:pd(v)-0.9,30,35); print("N",N,"Pd=0.9 at",round(c90,2))
rng=np.random.default_rng(101); M=1500
cs=np.arange(30,37); sim=[]
for cn in cs:
    snr=10**(cn/10)/B
    ph=np.cumsum(rng.choice([-1,1],(M,N))*np.pi/2*0.5,1)+rng.uniform(0,2*np.pi,(M,1))   # constant-envelope phase walk
    x=np.sqrt(snr)*np.exp(1j*ph)+(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))/np.sqrt(2)
    sim.append(np.mean(2*np.sum(abs(x)**2,1)>g))
print(dict(zip(cs,np.round(sim,3))))
fig,ax=plt.subplots(figsize=(W,2.45))
ax.plot(c,pd(c),color=TEAL,lw=1.4,label=f"theory: noncentral χ², 2N = {2*N} dof")
ax.plot(c,pdg(c),color=ORANGE,ls="--",lw=1.1,label="Gaussian approximation")
ax.plot(cs,sim,"o",color=MAG,label="simulation, 1500 trials per point")
ax.axhline(0.9,color=GREY,ls=":",lw=0.7); ax.axvline(c90,color=GREY,ls=":",lw=0.7)
ax.annotate(f"Pd = 0.9 at\n{c90:.1f} dB-Hz",xy=(c90,0.9),xytext=(c90+0.5,0.42),fontsize=7.5,color=INK,
            arrowprops=dict(arrowstyle="-",color=GREY,lw=0.6))
ax.set_xlim(29,38); ax.set_ylim(0.1,1.03)
ax.set_xlabel("C/N0 (dB-Hz)"); ax.set_ylabel("probability of detection")
ax.legend(loc="lower right",borderaxespad=0.2)
fig.tight_layout(); save(fig,"ch10_pd_vs_cn0")
