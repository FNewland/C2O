# Fig 12.10: eye diagrams. BPSK RRC 0.35 (TX+MF), Es/N0 14 dB; on time, 0.25 symbol late; and 10.4167 sps folded at 10.
import numpy as np
from rrc import rrc
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(10)
sps=32; Ns=400
a=rng.choice([-1.,1.],Ns); h=rrc(0.35,sps,8); u=np.zeros(Ns*sps); u[::sps]=a
n=rng.normal(size=len(u))*np.sqrt(sps*10**(-1.4)/2)
y=np.convolve(u,np.convolve(h,h))[len(h)-1:][:len(u)]+np.convolve(n,h)[(len(h)-1)//2:][:len(u)]/np.sqrt(sps)
fig,axs=plt.subplots(1,3,figsize=(W,2.2),sharey=True)
tt=np.arange(-sps,sps+1)/sps
def eye(ax,yy,sp,col,mark=None):
    for k in range(10,150):
        c=int(round(k*sp)); seg=yy[c-int(sp):c+int(sp)+1]
        ax.plot(np.linspace(-1,1,len(seg)),seg,color=col,lw=0.3,alpha=0.45)
    if mark is not None:
        ks=np.arange(10,Ns-10); v=yy[(ks*sp+mark*sp).astype(int)]
        ax.plot(np.full(len(v),mark),v,"o",color=MAG,ms=1.6,alpha=0.6)
eye(axs[0],y,sps,TEAL,0.0); eye(axs[1],y,sps,TEAL,0.25)
# fractional sps: 100 kS/s, 9600 Bd -> 10.4167 sps; folded at 10
sps2=100000/9600; up=48
u2=np.zeros(int(Ns*sps2*up)+up); u2[(np.arange(Ns)*sps2*up).astype(int)]=a
h2=rrc(0.35,int(round(sps2*up)),6); y2=np.convolve(u2,np.convolve(h2,h2))[len(h2)-1:][:len(u2)][::up]
y2=y2/np.mean(abs(y2[(np.arange(5,Ns-5)*sps2).round().astype(int)]))+rng.normal(size=len(y2))*0.15
for k in range(10,150):
    c=k*10; seg=y2[c-10:c+11]; axs[2].plot(np.linspace(-1,1,len(seg)),seg,color=ORANGE,lw=0.3,alpha=0.5)
for ax,t in zip(axs,["eye centre","0.25 symbol late","10.4167 sps folded at 10"]):
    ax.set_title(t,fontsize=7.5,fontweight="normal"); ax.set_xlabel("time (symbols)"); ax.set_xticks([-1,0,1])
axs[0].set_ylabel("matched-filter output"); axs[0].set_ylim(-1.9,1.9)
fig.tight_layout(w_pad=0.4); save(fig,"ch12_eyes")
