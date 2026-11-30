import math, numpy as np
print("=== Battery cycle-life fit (Preger et al. 2020, 25C, C/2 discharge, EOL 80%) ===")
efc={'LFP':{0.2:7800,0.6:7200,1.0:6400},'NMC':{0.2:2150,0.6:1650,1.0:430},'NCA':{0.2:1450,0.6:640,1.0:230}}
fits={}
for ch,d in efc.items():
    D=np.array(sorted(d)); N=np.array([d[x]/x for x in D])
    k,lnA=np.polyfit(np.log(D),np.log(N),1); A=math.exp(lnA); fits[ch]=(A,-k)
    print(ch,"cycles at data DoD:",dict(zip(D,N.round(0))),"fit N=%.0f*DoD^-%.2f"%(A,-k))
    print("  table:",{dd:int(round(A*dd**k,-2)) for dd in [0.8,0.5,0.3,0.25,0.2,0.1]})
need=3*365*1440/94.6; print("EOSat 3yr eclipses",round(need))
A,k=fits['NMC']; print("NMC DoD for 3yr:",(need/A)**(-1/k))
E1=3.5*0.597/0.95; print("eclipse energy from battery Wh",E1)
for Eb in [11,20,43]: dd=E1/Eb; print(" Eb",Eb,"DoD",round(dd,3),"NMC cycles",round(A*dd**-k),"NCA",round(fits['NCA'][0]*dd**-fits['NCA'][1]))
print("UniSat 6mo eclipses",round(0.5*365*1440/92.6))
for dd in [0.5,0.033,0.063]: print(" uni DoD",dd,"NMC",round(A*dd**-k))
print("=== EOSat-3U equipment list ===")
eq=[("P31u",1,0.100,0.16,8),("BP4",1,0.270,0,5),("HaWK 17A-42",1,0.424,0,25),("NanoMind Z7000",1,0.077,2.3,12),
("RW-0.01",4,0.122,1.05,32),("CR0002",3,0.0165,25/51,9),("NST",1,0.35,1.5,35),("NCSS-SA05",6,0.005,0.05,6),
("S-band TX",1,0.25,11.0,15),("S-band antenna",1,0.064,0,3),("Payload",1,1.50,5.0,150),("ISIS 3U",1,0.304,0,8),("Harness",1,0.15,0,5)]
R=1.5782;M=0;C=0
for n,q,m,p,c in eq: M+=q*m;C+=c; print(f"{n:16s} q{q} mass {q*m:.3f} kg  P {q*p:.2f} W  {c} kEUR = {c*R:.1f} kCAD")
print("CBE",round(M,4),"vs 3.68 diff %",round((M/3.68-1)*100,1))
mev=M*1.2; tot=mev*1.2; print("uniform: MEV",round(mev,3),"sys",round(tot,3),"margin",round(6-tot,3),round((6-tot)/6*100,1),"%")
cots=M-1.5-0.15; mev2=cots*1.05+1.65*1.2; tot2=mev2*1.2; print("itemised: MEV",round(mev2,3),"tot",round(tot2,3),"margin",round(6-tot2,3),round((6-tot2)/6*100,1))
print("cost kEUR",C,"kCAD",round(C*R,1),"ceiling 320->",320*R)
print("EPS mass",0.1+0.27+0.424,"AOCS",4*.122+3*.0165+.35+.03,"TTC",.25+.064)
mtq=25/51
modes={'Imaging':dict(Payload=5.0,ST=1.5,RW=4.2,OBC=2.3,EPS=0.16,MTQ=3*mtq,SS=0.3),}
img=sum(modes['Imaging'].values()); print("imaging sum (old set)",round(img,2),"vs 8 ->",round(8-img,2))
# full mode re-run
L=dict(OBC=[1.0,1.0,2.3,2.3,1.0],EPS=[.16]*5,AOCS=[3*mtq+0.3, 1.5+0.44+0.3, 1.5+4.2+3*mtq+0.3, 1.5+4.2+0.3, 1.5+0.44+0.3],
       Payload=[0,0,5.0,0,0],Comms=[1.2,1.2,1.2,11.0,1.2],Thermal=[0.5,1.0,0.5,1.0,0.5])
names=['Safe','Nominal','Imaging','Downlink','Eclipse']
tot=[sum(L[kk][i] for kk in L) for i in range(5)]
for kk in L: print(f"{kk:8s}",[round(x,2) for x in L[kk]])
print("TOTAL",[round(x,2) for x in tot])
duty=[0,0.45,0.10,0.07,0.38]; avg=sum(t*d for t,d in zip(tot,duty)); print("orbit avg",round(avg,2))
Ps=max(tot[2],tot[3]); Pe=tot[4]; ts,te=58.8,35.8; es=0.9; ee=0.92*0.95*0.90
eol=Ps/es+Pe*te/(ee*ts); Ld=0.975**3; LT=1-0.0019*37; bol=eol/(Ld*LT)
den=0.295*1361*math.cos(math.radians(23))*0.85*0.97
print("Psun",round(Ps,2),"Pecl",round(Pe,2),"EOL",round(eol,2),"BOL",round(bol,2),"area",round(bol/den,4),"den",round(den,1))
avail=42*math.cos(math.radians(23)); print("HaWK eff",round(avail,1),"margin",round(avail-bol,1),round((avail-bol)/avail*100,1),"%")
Eb=Pe*0.597/(0.25*0.95); print("battery E 25%",round(Eb,1),"x1.2",round(Eb*1.2,1))
Ee=Pe*0.597/0.95; dd=Ee/43; print("BP4 DoD",round(dd,3),"NMC cycles",round(A*dd**-k),"NCA",round(fits['NCA'][0]*dd**-fits['NCA'][1]))
print("DoD needed NCA 3yr",(need/fits['NCA'][0])**(-1/fits['NCA'][1]))
print("=== UniSat-1 ===")
uni=dict(OBC=0.3,EPS=0.16,TX=2.64,Mag=0.2); pk=sum(uni.values()); print("peak",pk,"margin vs 2.3",round(2.3-pk,2))
idle=0.3+0.16+0.18; sci=idle+0.2; dl=0.3+0.16+2.64; ecl=0.5
ua=[(idle,.5),(sci,.1),(dl,.05),(ecl,.35)]; uavg=sum(p*d for p,d in ua); print("modes",[round(p,2) for p,_ in ua],[round(p*d,3) for p,d in ua],"avg",round(uavg,3))
print("Ch9 margin",round(2.34-uavg,2),round((2.34-uavg)/2.34*100,0))
print("Ch8 margin vs 2 W",round(2-uavg,2),round((2-uavg)/2*100,0))
um=[200,196,50,30,24.5,20,50,30,50]
print("uni mass old 690; P31u+2 cells=196")
cb=200+196+50+30+60+20+50+30+50; print("cbe",cb, cb*1.2, cb*1.44)
print("=== Ch16 16.1.5 recompute ===")
cer={'EPS':(350,.85,0.79,24),'AOCS':(900,.85,0.92,63),'TT&C':(1200,.75,0.31,32),'OBC':(1200,.75,0.08,16),'Structure':(200,.80,0.30,13),'Payload':(2500,.70,1.50,79)}
for n,(a,b,m,c) in cer.items():
    v=a*m**b; print(n,m,round(v,1),"ratio",round(v/c,1))
