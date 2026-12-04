#!/usr/bin/env python3
"""S3 chapter 9 -- single-diode model of the EOSAT-1 cell and string.

A compact model used by the chapter 9 and 10 scripts (MPPT simulation, buck
operating points, string voltages). It is NOT the chapter 3 cell model; it is
fitted here, independently, to the same four datasheet points so that the
power-conditioning chapter can be read and rerun on its own.

Cell (EXT-S3-01, NASA SoA 2026 Table 3-1, AZUR 3G30-Advanced, AM0, 28 C):
    Voc 2.700 V, Vmp 2.411 V, Jsc 17.2 mA/cm2, Jmp 16.71 mA/cm2
Area 30.18 cm2 (EXT-S3-02 [ASSUMPTION]).
Temperature coefficients per cell:
    dVmp/dT -6.2 mV/K, dJmp/dT +0.01 mA/cm2/K       (EXT-S3-02 [ASSUMPTION])
    dVoc/dT -6.0 mV/K, dJsc/dT +0.010 mA/cm2/K      (EXT-S3-09 as proposed in
                                                     Chapter 5 [ASSUMPTION])
String: 18 cells in series (EXT-S3-03). EOL: 5 % voltage loss (EXT-S3-03
[ASSUMPTION]); the current factor is chosen so that Pmp falls by the config's
0.9175 EOL age factor: 0.9175 / 0.95 = 0.9658.

Unknowns of the single-diode model per cell (n, I0, Rs) are solved from three
conditions: I(Voc) = 0, I(Vmp) = Imp, dP/dV(Vmp) = 0, with Rsh fixed at
500 ohm per cell [ASSUMPTION: shunt resistance; it only shapes the curve
near Isc and does not move the MPP noticeably].

Run standalone to print the fit and its checks.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import brentq

K_B = 1.380649e-23
Q_E = 1.602176634e-19

AREA_CM2 = 30.18
VOC0, VMP0 = 2.700, 2.411
JSC0, JMP0 = 17.2e-3, 16.71e-3          # A/cm2
T_REF = 28.0
DVMP_DT, DVOC_DT = -6.2e-3, -6.0e-3     # V/K per cell
DJ_DT = 0.01e-3                         # A/cm2/K, both Jsc and Jmp
RSH = 500.0
N_SERIES = 18
EOL_V_FACTOR = 0.95
EOL_AGE = 1 - 0.0275 * 3.0              # eps.yaml linear law, 0.9175
EOL_I_FACTOR = EOL_AGE / EOL_V_FACTOR


def datasheet_points(T_c: float, eol: bool = False):
    """Voc, Vmp, Isc, Imp of one cell at temperature T_c (unit irradiance)."""
    dT = T_c - T_REF
    voc = VOC0 + DVOC_DT * dT
    vmp = VMP0 + DVMP_DT * dT
    isc = (JSC0 + DJ_DT * dT) * AREA_CM2
    imp = (JMP0 + DJ_DT * dT) * AREA_CM2
    if eol:
        voc, vmp = voc * EOL_V_FACTOR, vmp * EOL_V_FACTOR
        isc, imp = isc * EOL_I_FACTOR, imp * EOL_I_FACTOR
    return voc, vmp, isc, imp


class Cell:
    """Single-diode cell fitted at one temperature and life state."""

    def __init__(self, T_c: float = T_REF, eol: bool = False):
        self.T_c = T_c
        self.eol = eol
        self.voc, self.vmp, self.isc, self.imp = datasheet_points(T_c, eol)
        self.vt = K_B * (T_c + 273.15) / Q_E
        self._fit()

    def _cur(self, v, n, i0, rs, iph):
        # implicit in I: solve by Newton with a few iterations, vectorised
        i = np.full_like(np.asarray(v, dtype=float), iph)
        for _ in range(25):
            e = np.exp((v + i * rs) / (n * self.vt))
            f = iph - i0 * (e - 1) - (v + i * rs) / RSH - i
            df = -i0 * e * rs / (n * self.vt) - rs / RSH - 1
            i = i - f / df
        return i

    def _params(self, n, rs):
        """I0 and Iph that put the curve through Isc and Voc for given n, Rs."""
        vt = n * self.vt
        # Iph = Isc(1+Rs/Rsh) + I0(exp(Isc Rs/vt)-1);  0 = Iph - I0(exp(Voc/vt)-1) - Voc/Rsh
        a = self.isc * (1 + rs / RSH)
        b = math.expm1(self.isc * rs / vt)
        c = math.expm1(self.voc / vt)
        i0 = (a - self.voc / RSH) / (c - b)
        return i0, a + i0 * b

    def _mpp_residuals(self, n, rs):
        i0, iph = self._params(n, rs)
        vt = n * self.vt
        e = math.exp((self.vmp + self.imp * rs) / vt)
        f2 = iph - i0 * (e - 1) - (self.vmp + self.imp * rs) / RSH - self.imp
        g = i0 * e / vt + 1 / RSH
        f3 = self.imp - self.vmp * g / (1 + rs * g)
        return f2, f3

    def _fit(self):
        def rs_for(n):
            f = lambda rs: self._mpp_residuals(n, rs)[0]
            return brentq(f, 0.0, 0.5)

        def f3_of_n(n):
            return self._mpp_residuals(n, rs_for(n))[1]

        ns = np.linspace(1.0, 8.0, 141)
        vals = []
        for n in ns:
            try:
                vals.append(f3_of_n(n))
            except ValueError:
                vals.append(np.nan)
        vals = np.array(vals)
        k = np.where(np.isfinite(vals[:-1]) & np.isfinite(vals[1:])
                     & (np.sign(vals[:-1]) != np.sign(vals[1:])))[0][0]
        n = brentq(f3_of_n, ns[k], ns[k + 1])
        self.n, self.rs = float(n), float(rs_for(n))
        self.i0, self.iph = self._params(self.n, self.rs)

    def current(self, v, g: float = 1.0):
        """Cell current at voltage v (array) and relative irradiance g."""
        v = np.asarray(v, dtype=float)
        iph = self.iph * g
        return self._cur(v, self.n, self.i0, self.rs, iph)

    def voc_at(self, g: float) -> float:
        if g <= 0:
            return 0.0
        return brentq(lambda v: float(self.current(np.array([v]), g)[0]), 0.0, self.voc * 1.2)


class StringChannel:
    """n_par parallel strings of N_SERIES cells; optional current scale."""

    def __init__(self, T_c: float = T_REF, eol: bool = False, n_par: int = 1,
                 i_scale: float = 1.0):
        self.cell = Cell(T_c, eol)
        self.n_par = n_par
        self.i_scale = i_scale

    def current(self, v_string, g: float = 1.0):
        vc = np.asarray(v_string, dtype=float) / N_SERIES
        return np.maximum(self.cell.current(vc, g), 0.0) * self.n_par * self.i_scale

    def power(self, v_string, g: float = 1.0):
        v = np.asarray(v_string, dtype=float)
        return v * self.current(v, g)

    def mpp(self, g: float = 1.0):
        voc = self.cell.voc_at(g) * N_SERIES
        v = np.linspace(0.5 * voc, voc, 4001)
        p = self.power(v, g)
        k = int(np.argmax(p))
        return float(v[k]), float(p[k]), voc


def shaded_string_current(cell: Cell, v_string, g_lit: float, g_shade: float,
                          n_shaded: int, v_bypass: float = 0.6,
                          i_scale: float = 1.0):
    """String of N_SERIES cells with n_shaded cells at g_shade, one bypass
    diode per cell (EnduroSat SCAs carry an integral bypass diode). Returns
    the string current for each string voltage by inverting V(I)."""
    i_grid = np.linspace(0.0, cell.iph * g_lit * 0.9999, 3000)

    def v_of_i(cellg, i):
        # voltage of one cell carrying current i; bypassed below -v_bypass
        out = np.empty_like(i)
        for k, ik in enumerate(i):
            f = lambda v: float(cell.current(np.array([v]), cellg)[0]) - ik
            lo = -v_bypass
            if f(lo) < 0:          # cell cannot carry ik even at -v_bypass:
                out[k] = -v_bypass  # bypass diode conducts
            else:
                out[k] = brentq(f, lo, cell.voc * 1.2)
        return out

    v_lit = v_of_i(g_lit, i_grid)
    v_sh = v_of_i(g_shade, i_grid)
    v_str = (N_SERIES - n_shaded) * v_lit + n_shaded * v_sh
    order = np.argsort(v_str)
    return np.interp(np.asarray(v_string, float), v_str[order], i_grid[order] * i_scale,
                     left=i_grid[order][0] * i_scale, right=0.0)


if __name__ == "__main__":
    for T, eol in ((28.0, False), (65.0, False), (65.0, True), (-60.0, False)):
        c = Cell(T, eol)
        ch = StringChannel(T, eol)
        vm, pm, voc = ch.mpp()
        ff = (c.vmp * c.imp) / (c.voc * c.isc)
        print(f"T={T:6.1f} C eol={eol!s:5}  n={c.n:.3f} I0={c.i0:.3e} A Rs={c.rs*1e3:.1f} mOhm  "
              f"string Voc={voc:.2f} V Vmp={vm:.2f} V Pmp={pm:.2f} W  "
              f"(datasheet 18xVmp={18*c.vmp:.2f} V, 18xVmpxImp={18*c.vmp*c.imp:.2f} W) FF={ff:.3f}")
