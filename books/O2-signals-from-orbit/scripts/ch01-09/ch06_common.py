import numpy as np
c = 299792458.0
def slant(el_deg, h=600.0, R=6378.0):
    e = np.radians(el_deg); return np.sqrt((R+h)**2 - (R*np.cos(e))**2) - R*np.sin(e)
def fspl(d_km, f_hz): return 20*np.log10(4*np.pi*d_km*1e3*f_hz/c)
def gr(el):  # omni pattern assumed in section 6.5: -2 at 0, 0 at 10, 3 at 30, 5.5 at 90 (linear between)
    return np.interp(el, [0, 10, 30, 90], [-2.0, 0.0, 3.0, 5.5])
def cn0(el, T, f=437.25e6, Pt=0, Gt=0, Lsat=1, Lpol=3, Latm=0.5):
    return Pt + Gt - Lsat - fspl(slant(el), f) - Lpol - Latm + gr(el) + 228.6 - 10*np.log10(T)
if __name__ == "__main__":
    for e in (90, 30, 10, 0): print(e, round(float(slant(e)), 1), round(float(fspl(slant(e), 437.25e6)), 1), round(float(cn0(e, 1932)), 1))
    el = np.linspace(5, 90, 8501)
    for T in (440, 1932, 4632):
        v = cn0(el, T); ok = el[v >= 53.2]; print(T, ok.min() if ok.size else None)
    m = cn0(el, 1932) - 10*np.log10(1200) - 13.4; print("1200 closes", el[m >= 0].min())
    print("146 fspl", fspl(slant(90), 145.935e6), fspl(slant(0), 145.935e6))
