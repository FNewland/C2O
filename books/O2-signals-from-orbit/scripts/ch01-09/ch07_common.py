"""Idealised elevation patterns used by ch07_patterns and ch07_pass_antennas (dBi / dBic against elevation, degrees).
The rev 3 formulas were not available; these reproduce the stated peaks (monopole 2 dBi, turnstile/eggbeater 5 dBic,
QFH 2 dBic, Lindenblad 2 dBic, Yagi 12 dBi with a 45 deg beam pointed at 40 deg) and the text's statement that the
overhead omni loses 13 dB between the zenith and 10 deg once path loss is added."""
import numpy as np
def g_monopole(el): return 2 + 20*np.log10(np.clip(np.abs(np.cos(np.radians(el))), 1e-6, None))
def g_turnstile(el): return 5 + 10*np.log10((1 + np.sin(np.radians(el))**2)/2)
def g_qfh(el): return 2 + 10*np.log10(0.55 + 0.45*np.sin(np.radians(np.clip(el, 0, 180))))
def g_linden(el): return 2 + 10*np.log10(0.46 + 0.54*np.abs(np.sin(np.radians(2*el))))
def g_yagi(el, point=40.0, bw=45.0): return np.maximum(12 - 12*((el - point)/bw)**2, -20)
