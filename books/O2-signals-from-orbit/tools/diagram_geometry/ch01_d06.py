# Bandwidth definitions on an exact MSK power spectrum (dB): S(f) ~ [cos(2 pi f T)/(1-16 f^2 T^2)]^2, f in units of Rs=1/T
import numpy as np
f = np.linspace(-2.6, 2.6, 5201)
with np.errstate(divide='ignore', invalid='ignore'):
    S = (np.cos(2*np.pi*f) / (1 - 16*f**2))**2
S[np.isclose(np.abs(f), 0.25)] = (np.pi/4)**2   # limit at removable singularity
S /= S.max()
dB = np.maximum(10*np.log10(S + 1e-30), -40)
# measured widths
half = f[dB >= -3.0103]; w3 = half.max()-half.min()
ff = np.linspace(-200, 200, 4000001); 
with np.errstate(divide='ignore', invalid='ignore'):
    SS = (np.cos(2*np.pi*ff)/(1-16*ff**2))**2
SS[~np.isfinite(SS)] = (np.pi/4)**2
c = np.cumsum(SS); c /= c[-1]
f99 = ff[np.searchsorted(c, 0.995)]
print(f"-3dB width {w3:.3f} Rs, null-to-null 1.5 Rs, 99% width {2*f99:.3f} Rs")
XC, KX, Y0, KY = 340, 110, 22, 3.25
X = lambda v: XC + KX*v
Y = lambda d: Y0 - KY*d
pts = " L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in zip(f[::10], dB[::10]))
x3a, x3b = X(-w3/2), X(w3/2)
o = f'''<svg viewBox="0 0 640 198" role="img" aria-label="The power spectrum of an MSK signal in decibels, with a main lobe and side lobes. Three bandwidths are marked: the minus 3 dB width near the top, the 99 percent power width, and the null-to-null width at the base of the main lobe.">
<defs><marker id="c01arr4" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<rect x="{X(-f99):.1f}" y="{Y(0):.1f}" width="{X(f99)-X(-f99):.1f}" height="{Y(-40)-Y(0):.1f}" class="fig-acc" fill-opacity=".12" stroke="none"/>
<line x1="{X(-2.6):.1f}" y1="{Y(-40)+1:.1f}" x2="{X(2.6):.1f}" y2="{Y(-40)+1:.1f}" stroke="currentColor"/>
<line x1="{X(-2.6):.1f}" y1="{Y(0):.1f}" x2="{X(-2.6):.1f}" y2="{Y(-40)+1:.1f}" stroke="currentColor"/>
<g font-size="15" fill="currentColor" text-anchor="end">
<text x="{X(-2.6)-6:.1f}" y="{Y(0)+5:.1f}">0 dB</text><text x="{X(-2.6)-6:.1f}" y="{Y(-20)+5:.1f}">−20</text><text x="{X(-2.6)-6:.1f}" y="{Y(-40)+5:.1f}">−40</text></g>
<g stroke="currentColor"><line x1="{X(-2.6)-4:.1f}" y1="{Y(-20):.1f}" x2="{X(-2.6):.1f}" y2="{Y(-20):.1f}"/><line x1="{X(-2.6)-4:.1f}" y1="{Y(0):.1f}" x2="{X(-2.6):.1f}" y2="{Y(0):.1f}"/></g>
<text x="632" y="{Y(-40)+20:.1f}" font-size="15" fill="currentColor" text-anchor="end">frequency</text>
<path class="fig-sig" fill="none" stroke-width="2" d="M{pts}"/>
<line x1="{x3a:.1f}" y1="{Y(-3):.1f}" x2="{x3b:.1f}" y2="{Y(-3):.1f}" stroke="currentColor" marker-start="url(#c01arr4)" marker-end="url(#c01arr4)"/>
<text x="{X(-0.64):.1f}" y="{Y(-3)+5:.1f}" font-size="15" fill="currentColor" text-anchor="end">−3 dB (half-power) width</text>
<line x1="{X(-0.75):.1f}" y1="{Y(-40)+15:.1f}" x2="{X(0.75):.1f}" y2="{Y(-40)+15:.1f}" stroke="currentColor" marker-start="url(#c01arr4)" marker-end="url(#c01arr4)"/>
<text x="{X(0):.1f}" y="{Y(-40)+34:.1f}" font-size="15" fill="currentColor" text-anchor="middle">null-to-null width</text>
<text x="{X(0.85):.1f}" y="{Y(-11):.1f}" font-size="15" class="fig-acc" stroke="none">← 99 % of the power</text>
<text x="{X(0.85)+19:.1f}" y="{Y(-11)+18:.1f}" font-size="15" class="fig-acc" stroke="none">lies inside this band</text>
</svg>'''
open('tools/diagram_geometry/out/ch01_d06.svg', 'w').write(o)
