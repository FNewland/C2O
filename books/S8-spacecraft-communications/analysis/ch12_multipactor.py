"""S8 Ch 12: multipactor screening of the 2 W S-band chain (first-order, two-surface).

Classical resonance theory for a parallel-plate gap d at angular frequency w:
an electron leaving one surface with negligible velocity at RF phase phi crosses
in half a period when the gap voltage amplitude is
    V0 = m w^2 d^2 / (e (pi cos phi + 2 sin phi)),
lowest at tan phi = 2/pi.  Impact energy from the same solution.  A numerical
integration of the equation of motion checks the closed form.  Gaps: an air-spaced
50 ohm coaxial section with an SMA-size inner conductor (b/a = 2.30), and the
fringing gap at the patch's radiating edge (d ~ h).  Peak RF voltages from the
2 W carrier with a standing wave, and at the patch edge from the edge resistance.
"""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

ME, QE = 9.1093837e-31, 1.602176634e-19
F = 2200e6; W = 2 * np.pi * F
P = 2.0; Z0 = 50.0


def v_threshold(d, phi):
    return ME * W ** 2 * d ** 2 / (QE * (np.pi * np.cos(phi) + 2 * np.sin(phi)))


def impact_energy_eV(d, phi):
    V0 = v_threshold(d, phi)
    # velocity at t = pi/w: v = (e V0 / (m w d)) [cos(phi) - cos(phi + pi)] = 2 cos(phi) e V0/(m w d)
    v = QE * V0 / (ME * W * d) * 2 * np.cos(phi)
    return 0.5 * ME * v ** 2 / QE


def transit_check(d, phi):
    V0 = v_threshold(d, phi)
    def rhs(t, y):
        return [y[1], QE * V0 / (ME * d) * np.sin(W * t + phi)]
    sol = solve_ivp(rhs, [0, 2 * np.pi / W], [0.0, 0.0], max_step=1e-12, rtol=1e-10, atol=1e-14, dense_output=True)
    t = np.linspace(0, 2 * np.pi / W, 200001); x = sol.sol(t)[0]
    i = np.argmax(x >= d)
    return t[i] * W / np.pi       # transit time in half-periods (expect 1)


out = {}
phi_opt = np.arctan(2 / np.pi)
a = 1.27e-3 / 2; b = a * np.exp(50 / 60)        # air coax, Z0 = 60 ln(b/a)
gaps = {'air_coax_gap': b - a, 'patch_edge_h': 1.524e-3}
out['air_coax_b_over_a'] = b / a; out['air_coax_outer_mm'] = 2 * b * 1e3
for name, d in gaps.items():
    out[name] = dict(d_mm=d * 1e3, fd_GHz_mm=F / 1e9 * d * 1e3,
                     V_min=v_threshold(d, phi_opt), V_phi0=v_threshold(d, 0.0),
                     E_impact_eV_at_min=impact_energy_eV(d, phi_opt), E_impact_eV_phi0=impact_energy_eV(d, 0.0),
                     transit_half_periods_check=transit_check(d, phi_opt))
v_line = np.sqrt(2 * P * Z0)
g = 0.2                                           # VSWR 1.5 at the patch (E4)
out['V_peak_matched_line'] = v_line
out['V_peak_standing_wave'] = v_line * (1 + g)
R_edge = 330.2                                    # retuned square patch edge resistance (ch12_matching)
out['V_patch_edge_per_feed'] = np.sqrt(2 * (P / 2) * R_edge)
out['margin_coax_dB'] = 20 * np.log10(out['air_coax_gap']['V_min'] / out['V_peak_standing_wave'])
out['margin_patch_dB'] = 20 * np.log10(out['patch_edge_h']['V_min'] / out['V_patch_edge_per_feed'])
out['power_at_threshold_coax_W'] = (out['air_coax_gap']['V_min'] / (1 + g)) ** 2 / (2 * Z0)
Path(__file__).with_name('ch12_multipactor.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
