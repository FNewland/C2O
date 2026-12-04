#!/usr/bin/env python3
"""S1 Chapter 7 -- bolted joints, inserts and staking on EOSAT-1.

Writes analysis/out/ch07_joints.json.

  7A  Metric thread geometry (ISO 68-1 basic profile relations) for M2.5 and M3
  7B  Preload: torque-preload (nut factor K), NASA-STD-5020B Table 3 preload variation
      (torque control, non-lubricated, 35 %), 5 % relaxation (Table 1), thermal change
  7C  Joint stiffness: bolt (simplified effective length), clamped member (pressure cone,
      30 deg half-angle), stiffness factor phi, load-introduction factor n
  7D  WE 7.1 imager interface, four M3 A286 bolts: separation, slip, bolt tension at
      ultimate, tension-shear interaction, tightening stress, thread stripping, bearing
  7E  WE 7.2 thermal preload change over -20..+60 C (assembly at +20 C); titanium washer
  7F  WE 7.3 wing hinge-bracket bolts (M2.5) at 17 g
  7G  WE 7.4 staking of a tall capacitor on the OBC board (3-sigma board acceleration, Ch. 6)
  7H  Problem answers
"""
from __future__ import annotations

import json
import math

import ch05_common as C

R: dict = {}
mb = C.MAT["A286-1100"]
m6 = C.MAT["Al6061-T6"]


# ---------------------------------------------------------------------------- 7A
def thread(d, p):
    d2 = d - 0.649519 * p          # pitch diameter (ISO 68-1: d - 3/8*sqrt(3)*p... 0.6495p)
    d3 = d - 1.226869 * p          # minor diameter of the external thread
    ds = (d2 + d3) / 2
    As = math.pi / 4 * ds ** 2     # tensile stress area
    return dict(d=d, p=p, d2=d2, d3=d3, ds=ds, As=As, A_minor=math.pi / 4 * d3 ** 2)


M3, M25 = thread(3.0e-3, 0.5e-3), thread(2.5e-3, 0.45e-3)
R["M3"], R["M2.5"] = M3, M25


# ---------------------------------------------------------------------------- 7B, 7C
def preload(T, K, d, Gamma=0.35, relax=0.05, n_f=4):
    P_nom = T / (K * d)
    P_max = (1 + Gamma) * P_nom
    P_min_i_sep = (1 - Gamma) * P_nom
    P_min_i_slip = (1 - Gamma / math.sqrt(n_f)) * P_nom
    return dict(T=T, K=K, P_nom=P_nom, P_max=P_max,
                P_min_sep=P_min_i_sep * (1 - relax), P_min_slip=P_min_i_slip * (1 - relax))


def k_bolt(th, L_grip, E=mb["E"]):
    L_eff = L_grip + 0.8 * th["d"]             # [ASSUMPTION] 0.4 d for the head + 0.4 d for the engaged thread
    return E * th["As"] / L_eff, L_eff


def k_cone(E, L, Dw, dh, alpha_deg=30.0):
    """Single frustum from the head bearing face through clamped thickness L (tapped joint)."""
    ta = math.tan(math.radians(alpha_deg))
    num = (2 * L * ta + Dw - dh) * (Dw + dh)
    den = (2 * L * ta + Dw + dh) * (Dw - dh)
    return math.pi * E * dh * ta / math.log(num / den)


def thread_strip_area(d, d2, p, Le):
    """Shear area of an internal thread along the cylinder at the major diameter d.

    Fraction of each pitch occupied by the internal tooth at diameter d:
    1/2 + (d - d2) * tan(30 deg) / p * 2 / 2 = 1/2 + (d - d2) / (sqrt(3) p).
    """
    return math.pi * d * Le * (0.5 + (d - d2) / (math.sqrt(3) * p))


def tightening_stress(P, th, mu_t=0.15):
    T_th = P * (th["p"] / (2 * math.pi) + mu_t * th["d2"] / (2 * math.cos(math.radians(30))))
    sig = P / th["As"]
    tau = 16 * T_th / (math.pi * th["ds"] ** 3)
    return dict(T_thread=T_th, sigma=sig, tau=tau, sigma_vm=math.sqrt(sig ** 2 + 3 * tau ** 2))


# joint definition, imager bracket foot on the -Z deck (tapped helical-coil insert in the deck)
T_M3 = 1.2           # N m installation torque [ASSUMPTION]
K_nom = 0.20         # nut factor, dry A286 in a stainless insert [ASSUMPTION]
L_grip = 4.5e-3      # bracket foot 4.0 mm + washer 0.5 mm [ASSUMPTION]
Dw, dh = 5.5e-3, 3.4e-3
s_b = 0.070          # bolt-pattern side (square), m (Ch. 6, E-13 pattern)
h_cg = 0.176 / 2     # imager CG above the interface (half of the 176 mm length)
n_load = 0.5         # load-introduction factor [ASSUMPTION]
mu_slip = 0.10       # NASA-STD-5020B 4.4.6: coated (conversion-coated) faying surfaces

kb, Leff = k_bolt(M3, L_grip)
kc = k_cone(m6["E"], L_grip, Dw, dh)
phi = kb / (kb + kc)
pre = preload(T_M3, K_nom, M3["d"])

# ---------------------------------------------------------------------------- 7E (needed in 7D)
alpha_stack = (4.0e-3 * m6["alpha"] + 0.5e-3 * mb["alpha"]) / L_grip
kser = 1 / (1 / kb + 1 / kc)
th = {}
for dT in (-40.0, +40.0):
    dP = (alpha_stack - mb["alpha"]) * dT * L_grip * kser
    th[f"{dT:+.0f}K"] = dP
alpha_stack_ti = (4.0e-3 * m6["alpha"] + 0.5e-3 * 8.6e-6) / L_grip     # Ti-6Al-4V washer, alpha [ASSUMPTION]
th_ti = {f"{dT:+.0f}K": (alpha_stack_ti - mb["alpha"]) * dT * L_grip * kser for dT in (-40.0, 40.0)}
R["WE7.2"] = dict(alpha_stack=alpha_stack, k_series=kser, dP=th, alpha_stack_ti=alpha_stack_ti,
                  dP_ti_washer=th_ti, T_assembly_C=20.0, range_C=[-20.0, 60.0])
dP_cold = min(0.0, th["-40K"])
dP_hot = max(0.0, th["+40K"])
P_min_sep = pre["P_min_sep"] + dP_cold
P_min_slip = pre["P_min_slip"] + dP_cold
P_max = pre["P_max"] + dP_hot

# ---------------------------------------------------------------------------- 7D WE 7.1
F3s = C.M_IMAGER * 3 * C.miles(300.0, 10.0, float(C.envelope([300.0])[0])) * C.G0   # 444 N (H5.4)
cases = {
    "axial": dict(T=F3s / 4, V=0.0),
    "lateral": dict(T=F3s * h_cg / (2 * s_b), V=F3s / 4),
}
f_gap = C.DF_B * C.FOSY * C.KLD        # 1.98: DLL x FOS gapping/sliding (Table 4-4, "other") x KLD
f_y = C.DF_B * C.FOSY * C.KLD          # 1.98
f_u = C.DF_B * C.FOSU * C.KLD          # 2.25
Pu_bolt = M3["As"] * mb["su"]
Py_bolt = M3["As"] * mb["sy"]
Vu_bolt = 0.6 * mb["su"] * M3["A_minor"]        # shear through the threads [ASSUMPTION 0.6 su]
out = {}
for name, c in cases.items():
    T, V = c["T"], c["V"]
    sep = P_min_sep / (f_gap * (1 - n_load * phi) * T) - 1 if T > 0 else None
    slip = (mu_slip * (P_min_slip - (1 - n_load * phi) * f_gap * T) / (f_gap * V) - 1) if V > 0 else None
    Tu = f_u * T
    separated_at_ult = (1 - n_load * phi) * Tu >= pre["P_min_sep"] + dP_cold
    Pb_u = Tu if separated_at_ult else P_max + n_load * phi * Tu
    Rt = Pb_u / Pu_bolt
    Rs = f_u * V / Vu_bolt
    inter = 1 / math.sqrt(Rt ** 2 + Rs ** 2) - 1
    Pb_y = P_max + n_load * phi * f_y * T
    out[name] = dict(T_limit=T, V_limit=V, MoS_separation=sep, MoS_slip=slip,
                     separated_at_ultimate=separated_at_ult, Pb_ult=Pb_u,
                     MoS_tension_ult=Pu_bolt / Pb_u - 1, MoS_yield=Py_bolt / Pb_y - 1,
                     Rt=Rt, Rs=Rs, MoS_interaction=inter,
                     T_sep_limit=P_min_sep / (1 - n_load * phi))
tight = tightening_stress(P_max, M3)
Le = 1.5 * M3["d"]
A_parent = thread_strip_area(M3["d"], M3["d2"], M3["p"], Le)
d_ins = 3.65e-3                                  # helical-coil insert outer thread diameter, M3 [ASSUMPTION]
A_ins = thread_strip_area(d_ins, d_ins - (M3["d"] - M3["d2"]), M3["p"], Le)
tau_u6 = 0.6 * m6["su"]
strip_parent = A_parent * tau_u6
strip_insert = A_ins * tau_u6
bearing = f_u * cases["lateral"]["V"] / (M3["d"] * 4.0e-3)
R["WE7.1"] = dict(T_install=T_M3, K=K_nom, L_grip=L_grip, L_eff=Leff, k_bolt=kb, k_member=kc, phi=phi,
                  n=n_load, preload=pre, dP_cold=dP_cold, dP_hot=dP_hot, P_min_sep=P_min_sep,
                  P_min_slip=P_min_slip, P_max=P_max, F3sigma=F3s, factors=dict(gap=f_gap, yld=f_y, ult=f_u),
                  bolt_Pu=Pu_bolt, bolt_Py=Py_bolt, bolt_Vu=Vu_bolt, mu=mu_slip, cases=out,
                  tightening=tight, yield_usage_tightening=tight["sigma_vm"] / mb["sy"],
                  Le=Le, A_strip_parent=A_parent, A_strip_insert=A_ins,
                  strip_parent=strip_parent, strip_insert=strip_insert,
                  strip_ratio_parent=strip_parent / Pu_bolt, strip_ratio_insert=strip_insert / Pu_bolt,
                  bearing_stress_ult=bearing, s_b=s_b, h_cg=h_cg)
tn = tightening_stress(pre["P_nom"], M3)
R["WE7.1"]["torque_split_nominal"] = dict(T_thread=tn["T_thread"], frac_thread=tn["T_thread"] / T_M3,
                                          T_helix=pre["P_nom"] * M3["p"] / (2 * math.pi),
                                          frac_helix=pre["P_nom"] * M3["p"] / (2 * math.pi) / T_M3)
R["WE7.1"]["slip_detail"] = dict(friction_available=mu_slip * (P_min_slip - (1 - n_load * phi) * f_gap * cases["lateral"]["T"]),
                                 shear_factored=f_gap * cases["lateral"]["V"],
                                 bolt_share_ult=n_load * phi * f_u * cases["lateral"]["T"],
                                 kc_over_kb=kc / kb)
# slip at mu = 0.20 (bare, cleaned faying surfaces) and the dowel-pin fix
c_l = cases["lateral"]
R["WE7.1"]["MoS_slip_mu0.20"] = 0.20 * (P_min_slip - (1 - n_load * phi) * f_gap * c_l["T"]) / (f_gap * c_l["V"]) - 1
V_ult_total = f_u * F3s
d_pin = 3.0e-3
R["WE7.1"]["pins"] = dict(n=2, d=d_pin, V_ult_total=V_ult_total, V_ult_pin=V_ult_total / 2,
                          tau_pin=V_ult_total / 2 / (math.pi * d_pin ** 2 / 4),
                          bearing_bracket=V_ult_total / 2 / (d_pin * 4.0e-3))
# three-bolt variant (problem 4): equilateral pattern on the same 70 mm circle-of-bolts? use worst bolt
# For three bolts on a circle of radius r = s_b / sqrt(2), moment about the axis through one bolt and
# the centre gives the largest tension when the moment axis passes through two bolts (heel line):
r3 = s_b / math.sqrt(2)
lever_heel = 1.5 * r3                           # distance from the line of two bolts to the third
T3 = F3s * h_cg / lever_heel                    # third bolt carries the whole couple about the heel line
V3 = F3s / 3
sep3 = P_min_sep / (f_gap * (1 - n_load * phi) * T3) - 1
slip3 = mu_slip * (P_min_slip - (1 - n_load * phi) * f_gap * T3) / (f_gap * V3) - 1
R["P7.4"] = dict(T_bolt=T3, V_bolt=V3, MoS_separation=sep3, MoS_slip=slip3)

# ---------------------------------------------------------------------------- 7F WE 7.3
T_M25 = 0.50                                   # [ASSUMPTION]
pre25 = preload(T_M25, K_nom, M25["d"], n_f=4)
F_wing = C.M_WING * C.N_LAT * C.G0
V_bolt = F_wing / 4                            # in-plane 17 g on four hinge-bracket bolts
T_bolt = (F_wing / 2) / 4                      # out-of-plane: half of the wing on the two hinge brackets
slip25 = {}
for mu in (0.10, 0.20):
    slip25[f"mu_{mu:.2f}"] = mu * pre25["P_min_slip"] / (f_gap * V_bolt) - 1
Vu25 = 0.6 * mb["su"] * M25["A_minor"]
R["WE7.3"] = dict(T_install=T_M25, preload=pre25, F_wing=F_wing, V_bolt=V_bolt, T_bolt=T_bolt,
                  MoS_slip=slip25, MoS_shear_ult=Vu25 / (f_u * V_bolt) - 1,
                  MoS_sep=pre25["P_min_sep"] / (f_gap * T_bolt) - 1, bolt_Vu=Vu25,
                  bearing_ult=f_u * V_bolt / (M25["d"] * 2.0e-3))

# ---------------------------------------------------------------------------- 7G WE 7.4
c6 = json.load(open(C.OUT / "ch06_plates.json"))["WE6.4"]["cases"]["4_standoffs"]
a3 = c6["accel_3sigma_g"]
m_cap, h_cg_cap, d_lead, L_lead, s_lead = 2.0e-3, 6.0e-3, 0.6e-3, 3.0e-3, 3.5e-3   # [ASSUMPTION]
F_cap = m_cap * a3 * C.G0
# unstaked: two leads share the lateral load as cantilevers from the board, moment arm = lead stand-off
# plus body CG height
I_lead = math.pi * d_lead ** 4 / 64
M_lead = (F_cap / 2) * (L_lead + h_cg_cap)
sig_lead = M_lead * (d_lead / 2) / I_lead
# staked: two fillets 8 mm long, 2 mm bonded width on the board
A_bond = 2 * 8.0e-3 * 2.0e-3
tau_bond = F_cap / A_bond
M_over = F_cap * h_cg_cap
peel_force = M_over / 8.0e-3                    # couple between the two fillets, 8 mm apart
sig_peel = peel_force / (8.0e-3 * 2.0e-3)
f_bond = C.DF_B * C.FOSU * C.KLD
cycles = c6["f1"] * 60.0
R["WE7.4"] = dict(a3_board_g=a3, f_board=c6["f1"], m=m_cap, F=F_cap, sigma_lead_unstaked=sig_lead,
                  tau_bond=tau_bond, sigma_peel=sig_peel, factor=f_bond,
                  bond_allow=5.0e6, MoS_bond=5.0e6 / (f_bond * max(tau_bond, sig_peel)) - 1,
                  cycles_per_axis=cycles)

# ---------------------------------------------------------------------------- 7H problems
p1 = dict(P_max=1.0 / (0.15 * 3e-3), P_min=1.0 / (0.25 * 3e-3))
p1["ratio"] = p1["P_max"] / p1["P_min"]
R["P7.1"] = p1
R["P7.2"] = dict(phi=0.2, n=0.5, F_sep_over_P=1 / (1 - 0.5 * 0.2))
A_p = thread_strip_area(3e-3, M3["d2"], 0.5e-3, 4.5e-3)
R["P7.3"] = dict(strip_no_insert=A_p * tau_u6, strip_insert=strip_insert, bolt_Pu=Pu_bolt)
R["P7.5"] = th_ti
R["P7.8"] = dict(P_target=0.65 * Py_bolt, T_required=K_nom * M3["d"] * 0.65 * Py_bolt,
                 P_max_at_that_torque=1.35 * 0.65 * Py_bolt)

if __name__ == "__main__":
    with open(C.OUT / "ch07_joints.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    print(json.dumps(R, indent=1, default=float))
