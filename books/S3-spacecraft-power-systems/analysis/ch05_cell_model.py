#!/usr/bin/env python3
"""S3 ch. 5 (also used by ch. 8) -- cell, string and bypass-diode model.

Single-diode model of the EOSAT-1 cell (AZUR 3G30-Advanced, EXT-S3-01) fitted
to the four datasheet points (Isc, Voc, Vmp, Imp) with a fixed shunt
resistance, translated to other temperatures and to 3-year EOL by refitting to
translated points, and summed in series into strings with optional bypass
diodes.  numpy + scipy only.

    I = IL - I0 [exp((V + I Rs)/(n Vt)) - 1] - (V + I Rs)/Rsh

Inputs (every one labelled):
  EXT-S3-01  Voc 2.700 V, Vmp 2.411 V, Jsc 17.2, Jmp 16.71 mA/cm2 (SoA2026 Table 3-1)
  EXT-S3-02  area 30.18 cm2 [ASSUMPTION], dVmp/dT -6.2 mV/K, dJmp/dT +0.010 mA/cm2/K [ASSUMPTION]
  EXT-S3-09  dVoc/dT -6.0 mV/K, dJsc/dT +0.010 mA/cm2/K [ASSUMPTION, this pass]
  EXT-S3-03  EOL voltage factor 0.95 [ASSUMPTION]; current factor 0.9175/0.95 so that
             Pmp(EOL)/Pmp(BOL) equals the config age factor 0.9175 (eps.yaml)
  Rsh        1e5 ohm cm2 = 3.31 kohm per cell [ASSUMPTION, same value as ch03_cell.py]
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq, fsolve

K_B = 1.380649e-23
Q_E = 1.602176634e-19

# ---- EXT-S3-01/02 datasheet point and coefficients
AREA_CM2 = 30.18
VOC0, VMP0 = 2.700, 2.411
JSC0, JMP0 = 17.2e-3, 16.71e-3          # A/cm2
ISC0, IMP0 = JSC0 * AREA_CM2, JMP0 * AREA_CM2
T_REF = 28.0
DVOC_DT = -6.0e-3                        # V/K  [ASSUMPTION EXT-S3-09]
DVMP_DT = -6.2e-3                        # V/K  [ASSUMPTION EXT-S3-02]
DJSC_DT = 0.010e-3                       # A/cm2/K [ASSUMPTION]
DJMP_DT = 0.010e-3                       # A/cm2/K [ASSUMPTION EXT-S3-02]
RSH = 1.0e5 / AREA_CM2                   # ohm: 1e5 ohm cm2 [ASSUMPTION], as ch03_cell.py
AGE_P = 1 - 0.0275 * 3                   # eps.yaml linear law, 0.9175
EOL_V = 0.95                             # [ASSUMPTION EXT-S3-03]
EOL_I = AGE_P / EOL_V


@dataclass
class Cell:
    IL: float
    I0: float
    n: float
    Rs: float
    Rsh: float
    T: float          # deg C
    pts: tuple        # (Isc, Voc, Vmp, Imp) the fit was made to

    @property
    def Vt(self) -> float:
        return K_B * (self.T + 273.15) / Q_E

    def current(self, V: float) -> float:
        """I(V) by solving the implicit equation (forward and reverse bias)."""
        a = self.n * self.Vt

        def f(I):
            x = (V + I * self.Rs) / a
            return self.IL - self.I0 * (math.exp(min(x, 700)) - 1) - (V + I * self.Rs) / self.Rsh - I
        lo, hi = -50.0, self.IL + 1.0
        return brentq(f, lo, hi, xtol=1e-12)

    def voltage(self, I: float, vbr: float | None = None) -> float:
        """V(I) for a given current (I may exceed IL: reverse bias)."""
        a = self.n * self.Vt

        def f(V):
            x = (V + I * self.Rs) / a
            ish = (V + I * self.Rs) / self.Rsh
            if vbr is not None and V < 0:
                # Bishop (1988) avalanche term: illustrative breakdown
                ish *= 1 + 0.002 * (1 - V / vbr) ** -3.0 if V > vbr * 0.999 else 1e6
            return self.IL - self.I0 * (math.exp(min(x, 700)) - 1) - ish - I
        return brentq(f, (vbr * 0.999 if vbr else -200.0), 4.0, xtol=1e-12)

    def mpp(self):
        vs = np.linspace(0, self.pts[1], 4001)
        ps = np.array([v * self.current(v) for v in vs])
        k = int(np.argmax(ps))
        return vs[k], ps[k] / vs[k] if vs[k] > 0 else 0.0, ps[k]


def fit(isc: float, voc: float, vmp: float, imp: float, T: float, rsh: float = RSH) -> Cell:
    """Fit IL, I0, n, Rs to the four points with dP/dV = 0 at the MPP."""
    Vt = K_B * (T + 273.15) / Q_E

    def params(n, Rs):
        # Isc and Voc equations eliminate IL and I0 analytically
        a = n * Vt
        I0 = (isc * (1 + Rs / rsh) - voc / rsh) / (math.exp(voc / a) - math.exp(isc * Rs / a))
        IL = I0 * (math.exp(voc / a) - 1) + voc / rsh
        return I0, IL, a

    def eqs(x):
        n, Rs = x
        I0, IL, a = params(n, Rs)
        e = math.exp((vmp + imp * Rs) / a)
        r3 = IL - I0 * (e - 1) - (vmp + imp * Rs) / rsh - imp
        # dI/dV at mpp from implicit differentiation must equal -Imp/Vmp
        g = I0 / a * e + 1 / rsh
        r4 = -g / (1 + g * Rs) + imp / vmp
        return [r3 / isc, r4 * vmp / imp]

    best = None
    for n0 in (2.5, 3.0, 3.5, 4.0, 4.5, 2.0, 1.5, 5.0, 6.0):
        for rs0 in (0.01, 0.03, 0.06, 0.1, 0.002, 0.15):
            try:
                sol, info, ier, msg = fsolve(eqs, [n0, rs0], full_output=True, xtol=1e-14)
            except (OverflowError, ZeroDivisionError, ValueError):
                continue
            if ier == 1 and sol[0] > 0.5 and sol[1] >= 0 and max(abs(r) for r in eqs(sol)) < 1e-9:
                best = sol
                break
        if best is not None:
            break
    if best is None:
        raise RuntimeError("single-diode fit failed")
    n, Rs = best
    I0, IL, _ = params(n, Rs)
    return Cell(IL, I0, n, Rs, rsh, T, (isc, voc, vmp, imp))


def points(T: float = T_REF, eol: bool = False):
    dT = T - T_REF
    isc = (JSC0 + DJSC_DT * dT) * AREA_CM2
    imp = (JMP0 + DJMP_DT * dT) * AREA_CM2
    voc = VOC0 + DVOC_DT * dT
    vmp = VMP0 + DVMP_DT * dT
    if eol:
        isc, imp, voc, vmp = isc * EOL_I, imp * EOL_I, voc * EOL_V, vmp * EOL_V
    return isc, voc, vmp, imp


_REF_FIT = None


def cell_at(T: float = T_REF, eol: bool = False) -> Cell:
    """Cell at temperature T (and EOL): n, Rs and Rsh held at the 28 C BOL fit;
    the photocurrent follows Isc(T) and I0 is set so that the open-circuit
    voltage equals Voc(T) (the usual translation of a lumped single-diode model;
    Vmp(T) is then an output, checked against the EXT-S3-02 coefficient)."""
    global _REF_FIT
    if _REF_FIT is None:
        _REF_FIT = fit(*points(T_REF, False), T_REF)
    r = _REF_FIT
    isc, voc, vmp, imp = points(T, eol)
    Vt = K_B * (T + 273.15) / Q_E
    a = r.n * Vt
    # IL from the short-circuit condition with the I0 that gives Voc (two equations, iterate)
    IL = isc * (1 + r.Rs / r.Rsh)
    for _ in range(50):
        I0 = (IL - voc / r.Rsh) / (math.exp(voc / a) - 1)
        IL = isc * (1 + r.Rs / r.Rsh) + I0 * (math.exp(isc * r.Rs / a) - 1)
    return Cell(IL, I0, r.n, r.Rs, r.Rsh, T, (isc, voc, vmp, imp))


def string_iv(cells: list[Cell], bypass: bool, n_pts: int = 600,
              vf_is: float = 1e-9, vf_n: float = 1.5, vbr: float = -10.0):
    """String I-V by summing cell voltages at each current.

    bypass=True: an ideal-law Si bypass diode (Is 1e-9 A, n 1.5, ~0.55-0.65 V at
    0.5 A) across every cell. bypass=False: shaded cells go into reverse bias
    with an illustrative breakdown at vbr [ASSUMPTION, illustrative only].
    Returns arrays (V, I).
    """
    Imax = max(c.IL for c in cells)
    Is = np.linspace(0, Imax * 0.999, n_pts)
    Vs = []
    for I in Is:
        vtot = 0.0
        for c in cells:
            if bypass:
                Vt = K_B * (c.T + 273.15) / Q_E

                def f(V):
                    x = (V + I * c.Rs) / (c.n * Vt)
                    icell = c.IL - c.I0 * (math.exp(min(x, 700)) - 1) - (V + I * c.Rs) / c.Rsh
                    idio = vf_is * (math.exp(min(-V / (vf_n * Vt), 700)) - 1)
                    return icell + idio - I
                vtot += brentq(f, -3.0, 4.0, xtol=1e-10)
            else:
                vtot += c.voltage(I, vbr=vbr)
        Vs.append(vtot)
    return np.array(Vs), Is


if __name__ == "__main__":
    for T, eol in ((28, False), (65, False), (65, True), (-60, False)):
        c = cell_at(T, eol)
        vmp, imp, pmp = c.mpp()
        print(f"T={T:>4} eol={eol!s:5}: IL={c.IL:.4f} A I0={c.I0:.3e} A n={c.n:.3f} "
              f"Rs={c.Rs*1e3:.1f} mohm | MPP {vmp:.3f} V (EXT {c.pts[2]:.3f}) {imp:.4f} A {pmp:.4f} W "
              f"FF={pmp/(c.pts[0]*c.pts[1]):.3f}")
