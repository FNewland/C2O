# Fig 10.cw: Morse beacon — same signal, seeds and decoder as tools/figs_rev3/rev3_figs.py, re-laid out for 4.43 in.
import sys, numpy as np
sys.path.insert(0,"tools/figs_rev3")
import morse_demo as M
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fs=1000; rng=np.random.default_rng(1)
u=M.keying("JR5YGJ KOSEN"); t=np.arange(len(u))/fs
A=1.2; x=A*u*np.cos(2*np.pi*120*t)+rng.normal(0,1,len(t))
snr_db=10*np.log10(A**2/2)
env=M.env_at(x,120,fs,10); txt,thr=M.decode(env,fs)
envc=M.env_at(x,420,fs,10); txtc,_=M.decode(envc,fs)
ok=0
for sd in range(100):
    r=np.random.default_rng(1000+sd); xx=A*u*np.cos(2*np.pi*120*t)+r.normal(0,1,len(t))
    ok+= M.decode(M.env_at(xx,120,fs,10),fs)[0]=="JR5YGJ KOSEN"
print("perfect reads in 100 draws:",ok,"| decoded:",txt,"| control:",txtc,"| snr",round(snr_db,2))
fig=plt.figure(figsize=(W,3.3)); gs=fig.add_gridspec(3,2,height_ratios=[0.7,1,1.25],hspace=1.05,wspace=0.35)
a=fig.add_subplot(gs[0,:]); a.plot(t,x,color=GREY,lw=0.25); a.set_xlim(0,t[-1]); a.set_ylabel("audio")
a.set_title(f"Keyed tone at −{abs(snr_db):.1f} dB in a 500 Hz band: hard to see",fontsize=8)
b=fig.add_subplot(gs[1,:]); m=t>0.25
b.plot(t[m],env[m],color=TEAL,lw=0.9,label="10 Hz channel envelope"); b.plot(t,u*A/2,color=ORANGE,lw=0.7,alpha=0.9,label="what was sent")
b.axhline(thr,color=MAG,ls="--",lw=0.8,label="threshold"); b.set_xlim(0,t[-1]); b.set_xlabel("time (s)",labelpad=1); b.set_ylabel("envelope")
b.legend(loc="upper center",ncol=3,bbox_to_anchor=(0.5,1.36),handlelength=1.4,columnspacing=0.9)
c=fig.add_subplot(gs[2,0])
P0=35.1; T=600; dt=0.1; tt=np.arange(0,T,dt); burst=((tt%P0)<12).astype(float)
e=0.2*burst+np.random.default_rng(7).normal(0,1,len(tt))
periods=np.arange(20,50,0.05); zs=[]
for P in periods:
    ph=((tt%P)/dt).astype(int); nb=int(P/dt)+1
    prof=np.bincount(ph,weights=e,minlength=nb)/np.maximum(np.bincount(ph,minlength=nb),1)
    w=int(12/dt); cs=np.convolve(np.r_[prof,prof[:w]],np.ones(w)/w,"valid")[:nb]
    zs.append(cs.max())
zs=np.array(zs); zz=(zs-np.median(zs))/(1.4826*np.median(abs(zs-np.median(zs))))
c.plot(periods,zz,color=TEAL,lw=1.0); c.axvline(P0,color=MAG,ls=":",lw=0.9); c.set_xlabel("trial repeat period (s)"); c.set_ylabel("fold score (z)")
c.set_title("Too weak to read? Fold",fontsize=8)
d=fig.add_subplot(gs[2,1]); d.axis("off")
d.text(0,1.0,"Decoded, 10 Hz channel:",fontweight="bold",color=INK,fontsize=7.5)
d.text(0,0.80,txt,fontsize=8.5,color=TEAL)
d.text(0,0.55,"Control, 300 Hz off the tone:",fontsize=7.5,color=INK)
d.text(0,0.36,txtc if txtc else "(nothing)",fontsize=8,color=GREY)
d.text(0,-0.05,"Synthetic signal; real KOSEN-1\nand RS-44 passes: Appendix D.",fontsize=7,color=GREY,style="italic")
save(fig,"ch10_cw_beacon")
