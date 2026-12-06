"""Chapter 6 numbers: hoisting test loads and the sling-loss case, lifting-lug screw check, transport
shock through a container isolator, dew point in the container, inhibit timeline, battery drain.

Run:  python3 books/V1-assembly-integration-test/analysis/ch06_handling_transport.py
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from v1b_common import load, Log

L = Log(6, "ch06_handling_transport.py", "Handling, storage and transport")
g0 = 9.80665

prop = load("subsystems/prop.yaml")
m_dry = prop["sc_dry_mass_kg"]        # 12.0 kg
m_prop = prop["propellant_mass_kg"]   # 0.378 kg iodine (iodine baseline 2026-12-04; was 0.400 kg)
m_wet = m_dry + m_prop
sim = load("simulation.yaml")
t_sep = sim["phases"]["separation_timer_s"] if "phases" in sim else 1800.0
eps = load("subsystems/eps.yaml")
cap_wh = eps["battery"]["capacity_wh"]
soc_init = sim["eps"]["initial"]["soc_pct"]
p_obc, p_rx = eps["obc_power_w"], eps["transponder_rx_power_w"]

# ------------------------------------------------------------------ hoisting (ECSS-E-ST-32-10 Table 4-2)
m_fix = 4.0  # kg handling fixture [ASSUMPTION]
m_lift = m_wet + m_fix
W = m_lift * g0
KQ_hoist, KQ_failsafe = 2.0, 1.0
L.add("C6.1", "Lifted mass, EOSAT-1 wet in handling fixture", m_lift, "kg", f"{m_wet:.3f} kg wet + 4.0 kg fixture [ASSUMPTION]", "–", fmt="{:.2f}")
L.add("C6.2", "Weight of lifted assembly", W, "N", "m g0", f"{m_lift:.3f} x 9.807", fmt="{:.1f}")
beta = math.radians(60.0)   # sling angle from horizontal [ASSUMPTION]
T_sling = W / (2 * math.sin(beta))
L.add("C6.3", "Static tension per sling, two legs at 60° from horizontal", T_sling, "N", "W/(2 sin 60°)",
      f"90° limit gives W/2 = {W/2:.1f} N", fmt="{:.1f}")
L.add("C6.4", "Hoisting test load per sling attachment (KQ = 2)", KQ_hoist * T_sling, "N", "ECSS-E-ST-32-10 Table 4-2 KQ 2", "–", fmt="{:.1f}")
theta0 = math.pi / 2 - beta   # remaining sling 30° from vertical after the other leg fails
T_fs_closed = W * (3 - 2 * math.cos(theta0))


def pendulum(t, y, Lp=0.6):
    th, w = y
    return [w, -g0 / Lp * math.sin(th)]


sol = solve_ivp(pendulum, (0, 2.0), [theta0, 0.0], max_step=1e-4, rtol=1e-10, atol=1e-12)
th, w = sol.y
T_num = np.max(m_lift * (g0 * np.cos(th) + 0.6 * w**2))
L.add("C6.5", "Peak tension in remaining sling after loss of one leg (swing from 30°)", T_fs_closed, "N",
      "T = W(3 − 2 cos θ0), θ0 = 30° [point-mass pendulum]",
      f"numerical pendulum integration {T_num:.1f} N; limit θ0 → 0 gives W", fmt="{:.1f}")
L.add("C6.6", "Fail-safe test load (KQ = 1) relative to nominal hoisting test load", T_fs_closed * KQ_failsafe / (KQ_hoist * T_sling), "–",
      "C6.5 / C6.4", "> 1 means the sling-loss case governs", fmt="{:.2f}")
# lifting-lug screws (GSE): 2 x M6 A4-70 take the whole fail-safe load
As_M6, Rp_A470 = 20.1e-6, 450e6
F_y = As_M6 * Rp_A470
FOS_gse = 3.0   # [ASSUMPTION: project rule for lifting GSE on yield; ECSS-E-ST-32-10 cl. 4.1.2a sets no GSE factor]
F_screw = T_fs_closed / 2
MoS = F_y / (FOS_gse * F_screw) - 1
L.add("C6.7b", "Load per lug screw, sling-loss case shared by two screws", F_screw, "N", "C6.5 / 2", "–", fmt="{:.0f}")
L.add("C6.7", "Yield load of one M6 A4-70 screw", F_y / 1000, "kN", "As 20.1 mm², Rp0.2 450 MPa", "σ·A", fmt="{:.2f}")
L.add("C6.8", "Margin of safety, 2 × M6 lug screws on the sling-loss load, FOS 3 on yield", MoS, "–",
      "C6.5/2 per screw", "MoS = F_y/(FOS F) − 1", fmt="{:.1f}")
rated = 25.0  # kg rated working load of the fixture [ASSUMPTION]
L.add("C6.9", "Fixture proof load at 2 × rated working load (25 kg rating)", 2 * rated * g0, "N",
      "[ASSUMPTION: project rule, 2 x rated load]", "rated load exceeds lifted mass 16.40 kg", fmt="{:.0f}")

# ------------------------------------------------------------------ transport shock through isolator
A_in, T_in = 15.0, 0.006         # g, s half-sine at container floor [ASSUMPTION]
f_iso, z_iso = 15.0, 0.10        # container isolator [ASSUMPTION]


def sdof_max(fn, zeta, A, T, tmax=0.4):
    wn = 2 * math.pi * fn

    def acc(t):
        return A * g0 * math.sin(math.pi * t / T) if t < T else 0.0

    def f(t, y):
        x, v = y  # relative displacement
        return [v, -acc(t) - 2 * zeta * wn * v - wn**2 * x]

    s = solve_ivp(f, (0, tmax), [0, 0], max_step=T / 200, rtol=1e-9, atol=1e-12)
    x, v = s.y
    abs_acc = -(2 * zeta * wn * v + wn**2 * x)   # absolute acceleration of mass
    return np.max(np.abs(abs_acc)) / g0, s


a_iso, _ = sdof_max(f_iso, z_iso, A_in, T_in)
a_rigid, _ = sdof_max(300.0, 0.05, A_in, T_in)
L.add("C6.10b", "Pulse duration × natural frequency, isolator / hard-mount", f"{f_iso*T_in:.2f} / {300*T_in:.1f}", "–", "6 ms; 15 Hz, 300 Hz", "<< 1 impulsive, > 1 quasi-static", "calculated")
L.add("C6.10", "Peak acceleration of spacecraft on 15 Hz isolators, 15 g 6 ms floor shock", a_iso, "g",
      "f 15 Hz, ζ 0.10, half-sine [ASSUMPTION]",
      f"impulsive upper bound ΔV·ω_n = 4 A T f_n = {4*A_in*T_in*f_iso:.1f} g; finite pulse and damping lower it", fmt="{:.2f}")
imp = 2 * A_in * g0 * T_in / math.pi * 2 * math.pi * f_iso / g0
L.vals["impulse_check"] = imp
L.add("C6.11", "Same shock, spacecraft hard-mounted (300 Hz, ζ 0.05)", a_rigid, "g", "same input", "quasi-static limit → A (×1 to ×2)", fmt="{:.1f}")
for lab, KQ in (("local transport and storage (KQ 2)", 2.0), ("other transport (KQ 1.4)", 1.4)):
    L.add(f"C6.12{'a' if KQ==2 else 'b'}", f"Isolated transport load × {lab}", KQ * a_iso, "g", "ECSS-E-ST-32-10 Table 4-2", "compare with QS 10 g axial", fmt="{:.2f}")
L.add("C6.13", "Hard-mounted transport load × 1.4 against 10 g axial QS limit", 1.4 * a_rigid / 10.0, "–",
      "C6.11; QS 10 g (series baseline)", "> 1: not enveloped by the launch design load", fmt="{:.2f}")

# ------------------------------------------------------------------ dew point (Magnus approximation)
def dew(Tc, rh):
    a, b = 17.62, 243.12
    gm = math.log(rh / 100) + a * Tc / (b + Tc)
    return b * gm / (a - gm)


L.add("C6.14", "Dew point of cleanroom air at 25 °C, 65 % RH (sealed into container)", dew(25, 65), "°C",
      "SPX-RPUG processing limits; Magnus a 17.62, b 243.12 °C", "RH 100 % returns dew point = T", fmt="{:.1f}")
L.add("C6.15", "Dew point at 20 °C, 30 % RH", dew(20, 30), "°C", "lower processing humidity", "–", fmt="{:.1f}")
assert abs(dew(10, 100) - 10) < 1e-9

# ------------------------------------------------------------------ inhibits and battery
t_dep_min = t_sep / 60
L.add("C6.16", "Separation timer (deployables and transmitters inhibited until expiry)", t_dep_min, "min", "simulation.yaml phases.separation_timer_s 1800", "CDS 30 min deployables: margin 0 min", fmt="{:.0f}")
drift = 12e-6 * t_sep
L.add("C6.16b", "Timer error from 12 ppm OBC clock drift over 1800 s", drift, "s", "series baseline clock drift 12 ppm", "1800 × 12e-6", fmt="{:.4f}")
t_beacon = 31.0   # O1 Ch. 14 / V1-X16
L.add("C6.17", "UHF beacon start minus CDS 45 min RF limit", t_beacon - 45.0, "min", "V1-X16 (≈31 min); CDS-14.1", "negative = deviation needing a waiver", fmt="{:.0f}")
p_q = p_obc + p_rx
L.add("C6.18", "Non-switchable load if the inhibits are bypassed (OBC + receiver)", p_q, "W", "eps.yaml 6.0 + 1.5 W", "–", fmt="{:.1f}")
L.add("C6.19", "Time to drain the battery from 90 % SoC through that load", cap_wh * soc_init / 100 / p_q, "h",
      "100 Wh x 0.90 / 7.5 W", "energy / power", fmt="{:.1f}")
soc_store = 50.0  # [ASSUMPTION, S3 owns]
L.add("C6.20", "Energy at the 50 % storage SoC", cap_wh * soc_store / 100, "Wh", "[ASSUMPTION: storage SoC 50 %, S3 owns]", "–", fmt="{:.0f}")
L.add("C6.21", "Battery voltage at 50 % SoC", 24.0 + 0.096 * soc_store, "V", "eps.yaml linear OCV", "midpoint = 28.8 V nominal", fmt="{:.1f}")

L.add("C6.22", "SoC change for a 0.3 V fall in open-circuit voltage", 0.3 / 0.096, "%", "linear OCV 0.096 V per %", "–", fmt="{:.1f}")
# ------------------------------------------------------------------ problem answers
m_p1 = m_wet + 6.0
W1 = m_p1 * g0
L.add("P6.1", "Two-point lift, 6 kg fixture, 60° slings: test load per attachment (KQ 2) / sling-loss peak", f"{2*W1/(2*math.sin(beta)):.0f} N / {W1*(3-2*math.cos(theta0)):.0f} N", "",
      "C6.4, C6.5 method", "–", "calculated")
L.add("P6.3", "Road trip 600 km at 60 km/h average: duration", 600 / 60, "h", "problem data", "–", fmt="{:.0f}")
a_iso25, _ = sdof_max(f_iso, 0.25, A_in, T_in)
L.add("P6.3b", "Isolated peak with ζ = 0.25 (same 15 Hz isolator)", a_iso25, "g", "C6.10 with ζ 0.25", "damping lowers the peak slightly for this pulse", fmt="{:.2f}")
L.write("Assumptions are marked in the Inputs column. ECSS-E-ST-32-10 factors apply to the spacecraft structure, "
        "not to GSE (clause 4.1.2a).")
