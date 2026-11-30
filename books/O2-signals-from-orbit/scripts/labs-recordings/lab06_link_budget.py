import numpy as np
C = 299792458.0
K_DB = 10*np.log10(1.380649e-23)
RE = 6371e3
def slant_range(el_deg, h):
    e = np.radians(el_deg)
    return np.sqrt((RE + h)**2 - (RE*np.cos(e))**2) - RE*np.sin(e)
def budget(el_deg, f=437.25e6, h=600e3, Pt_W=1.0, Gt=0.0, L_sat=1.0, L_pol=3.0,
           L_atm=0.5, L_point=0.0, Gr=None, Tsys=1932.0, Rb=9600.0, ebn0_req=13.35):
    if Gr is None:
        Gr = np.interp(el_deg, [0, 10, 30, 90], [-2.0, 0.0, 3.0, 5.5])
    d = slant_range(el_deg, h)
    C_dbw = (10*np.log10(Pt_W) + Gt - L_sat - 20*np.log10(4*np.pi*d*f/C)
             - L_pol - L_atm - L_point + Gr)
    cn0 = C_dbw - K_DB - 10*np.log10(Tsys)
    ebn0 = cn0 - 10*np.log10(Rb)
    return dict(C=C_dbw, GT=Gr - 10*np.log10(Tsys), cn0=cn0, ebn0=ebn0,
                margin=ebn0 - ebn0_req, d=d)
if __name__=="__main__":
    for el in (90,30,10):
        b=budget(el); print(el, {k:round(float(v),2) for k,v in b.items()}, 'fspl', 20*np.log10(4*np.pi*b['d']*437.25e6/C))
    print(budget(90,Tsys=440)); print(budget(30,Rb=1200)); print(budget(60,f=401.025e6))
