import numpy as np, sys
sys.path.insert(0,__import__("os").path.dirname(__file__))
from rrc import rrc
sps=8; Rs=9600; fs=sps*Rs; h=rrc(0.35,sps,8)
def sig(kind,Ns,rng):
    I=rng.choice([-1,1],Ns); Q=rng.choice([-1,1],Ns)
    up=lambda a:(lambda u:(u.__setitem__(slice(None,None,sps),a),u)[1])(np.zeros(Ns*sps))
    d=(len(h)-1)//2
    xi=np.convolve(up(I),h)[d:d+Ns*sps]; xq=np.convolve(up(Q),h)[d:d+Ns*sps]
    if kind=="BPSK": x=xi+0j
    elif kind=="QPSK": x=(xi+1j*xq)/np.sqrt(2)
    else: x=(xi+1j*np.roll(xq,sps//2))/np.sqrt(2)
    return x/np.sqrt(np.mean(abs(x)**2))
def lines(Ns,nsd,seed=1):
    out=[]
    for kind,M in (("BPSK",2),("QPSK",4),("OQPSK",4)):
        rng=np.random.default_rng(seed)
        x=sig(kind,Ns,rng); n=np.arange(len(x))
        x=x*np.exp(2j*np.pi*1000*n/fs)+nsd*(rng.normal(size=len(x))+1j*rng.normal(size=len(x)))/np.sqrt(2)
        P=abs(np.fft.fft(x**M))**2; f=np.fft.fftfreq(len(x),1/fs)
        k=np.argmin(abs(f-M*1000)); out.append(10*np.log10(P[k-2:k+3].max()/np.median(P)))
    return out
if __name__=="__main__":
    for Ns in [2048,4096,8192]:
        for nsd in [0.03,0.05,0.1]:
            print(Ns,nsd,np.round(lines(Ns,nsd),1))
