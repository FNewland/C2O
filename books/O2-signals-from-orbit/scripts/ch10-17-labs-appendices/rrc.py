import numpy as np
def rrc(beta,sps,span):
    t=np.arange(-span*sps,span*sps+1)/sps
    h=np.zeros_like(t)
    for i,tt in enumerate(t):
        if abs(tt)<1e-9: h[i]=1-beta+4*beta/np.pi
        elif abs(abs(4*beta*tt)-1)<1e-9: h[i]=beta/np.sqrt(2)*((1+2/np.pi)*np.sin(np.pi/(4*beta))+(1-2/np.pi)*np.cos(np.pi/(4*beta)))
        else: h[i]=(np.sin(np.pi*tt*(1-beta))+4*beta*tt*np.cos(np.pi*tt*(1+beta)))/(np.pi*tt*(1-(4*beta*tt)**2))
    return h/np.sqrt(np.sum(h**2))
