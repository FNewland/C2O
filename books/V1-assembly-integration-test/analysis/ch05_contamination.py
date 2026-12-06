"""Chapter 5 numbers: bake-out margins, bake equivalence, molecular deposit on the FPA window,
ESD (human-body model, bus voltage against the ECSS-E-ST-20 30 V threshold), problem answers.

Run:  python3 books/V1-assembly-integration-test/analysis/ch05_contamination.py
Writes analysis/NUMBERS_ch05.md and analysis/out_v1b/ch05.json.
"""
import math
import numpy as np
from v1b_common import load, limit, Log

L = Log(5, "ch05_contamination.py", "Cleanliness, contamination control and ESD")
R = 8.314462618  # J/(mol K)

# ---------------------------------------------------------------- inputs from configs
bat_red_hi = limit(0x0407)["red_high"]        # tcs.temp_battery
bat_eps_red_hi = limit(0x0102)["red_high"]    # eps.bat_temp (same band)
obc_red_hi = limit(0x0406)["red_high"]
pa_red_hi = limit(0x050F)["red_high"]
gyro_red_hi = limit(0x0273)["red_high"]
rw_red_hi = limit(0x0218)["red_high"]
fpa_red_hi = limit(0x0408)["red_high"]
tcs = load("subsystems/tcs.yaml")
fpa_set = tcs["fpa_envelope"]["setpoint_default_c"]
eps = load("subsystems/eps.yaml")
v0, v100 = eps["battery"]["soc_0_v"], eps["battery"]["soc_100_v"]
sim = load("simulation.yaml")
soc_init = sim["eps"]["initial"]["soc_pct"]
bus_cap = 33.4  # eps_basic.BUS_CAP_V, quoted in mcs/limits.yaml comment and simulation.yaml
mission = load("mission.yaml")
bands = mission["payload"]["bands"] if "payload" in mission else None
assert bat_red_hi == bat_eps_red_hi == 45.0

# external values
LSP_T1, LSP_t1 = 70.0, 3.0     # LSP-317 Table 1
LSP_T2, LSP_t2 = 60.0, 6.0
BPX_dis_max, BPX_chg_max = 60.0, 45.0   # GS-BPX
TS_surv_max, TS_op_max = 65.0, 50.0     # SIMERA-TS100
decon_target = 50.0                     # tc_catalog TCS_DECONTAMINATION_START "typically +50C"

# ---------------------------------------------------------------- bake-out margins (Table 5.x)
units = [
    ("Battery, MCS red-high (0x0407)", bat_red_hi, "limit"),
    ("Battery, BPX discharge maximum", BPX_dis_max, "rating"),
    ("Imager, TriScape100 survival maximum", TS_surv_max, "rating"),
    ("S-band PA, MCS red-high (0x050F)", pa_red_hi, "limit"),
    ("Gyro, MCS red-high (0x0273)", gyro_red_hi, "limit"),
    ("OBC, MCS red-high (0x0406)", obc_red_hi, "limit"),
    ("Wheels, MCS red-high (0x0218)", rw_red_hi, "limit"),
]
for i, (name, T, kind) in enumerate(units, 1):
    L.add(f"C5.1.{i}", f"{name} minus 70 / 60 °C bake", f"{T-LSP_T1:+.0f} / {T-LSP_T2:+.0f}", "K",
          f"{T:g} °C ({kind}); LSP-317 70 °C/3 h, 60 °C/6 h",
          "sign gives pass/fail; each limit read from config or datasheet", "calculated")
L.vals["bake_units"] = [(n, T, k) for n, T, k in units]

# ---------------------------------------------------------------- Arrhenius equivalence implied by LSP
T1, T2 = LSP_T1 + 273.15, LSP_T2 + 273.15
Ea = R * math.log(LSP_t2 / LSP_t1) / (1 / T2 - 1 / T1)
L.add("C5.2", "Activation energy implied by LSP 70 °C/3 h = 60 °C/6 h", Ea / 1000, "kJ/mol",
      "LSP-317 Table 1 pair, Arrhenius rate", "check: rate ratio exp(Ea/R(1/T2-1/T1)) returns 2.000", fmt="{:.1f}")
assert abs(math.exp(Ea / R * (1 / T2 - 1 / T1)) - 2) < 1e-9


def t_equiv(Tc, Tref=LSP_T1, tref=LSP_t1):
    return tref * math.exp(Ea / R * (1 / (Tc + 273.15) - 1 / (Tref + 273.15)))


bat_bake_T = BPX_chg_max - 5.0      # V1-X08
t40 = t_equiv(bat_bake_T)
L.add("C5.3", "Battery bake at 40 °C: duration equivalent to 70 °C/3 h", t40, "h",
      "Ea from C5.2; V1-X08 battery bake 40 °C [ASSUMPTION: same Ea for the battery's materials]",
      "rule of thumb x2 per 10 K: 3 h x 2^3 = 24 h (12 % lower)", fmt="{:.1f}")
L.add("C5.4", "Battery bake temperature margin to BPX 45 °C charge maximum", BPX_chg_max - bat_bake_T, "K",
      "GS-BPX", "–", fmt="{:.0f}")

# ---------------------------------------------------------------- molecular deposit on FPA window
m_nm = 40.0       # g of non-metallic material with a line of sight to the window [ASSUMPTION]
cvcm = 0.001      # 0.1 % CDS-14.1 2.1.7 limit (worst material that still passes)
F = 0.02          # fraction of emitted condensable mass that reaches the window [ASSUMPTION]
s = 1.0           # sticking coefficient at -15 °C, conservative [ASSUMPTION]
A_win = 10.0      # cm2, 50 x 20 mm window over the 45 mm array [ASSUMPTION]
rho = 1.0         # g/cm3 film density [ASSUMPTION]
k = 0.2           # 1/um absorption coefficient of the film at 443 nm [ASSUMPTION, P1 owns]
bake_frac = 0.10  # fraction of condensables left after the system bake [ASSUMPTION]
allow_loss = 0.02 # allowable transmission loss at 443 nm [ASSUMPTION, P1 owns]


def deposit(m=m_nm, c=cvcm, f=F, st=s, left=1.0, kk=k):
    mass_ug = m * c * f * st * left * 1e6          # ug
    areal = mass_ug / A_win                         # ug/cm2
    thick_um = areal * 1e-6 / rho * 1e4             # (g/cm2)/(g/cm3) = cm -> um
    loss = 1 - math.exp(-kk * thick_um)
    return mass_ug, areal, thick_um, loss


m0, a0, d0, l0 = deposit()
m1, a1, d1, l1 = deposit(left=bake_frac)
d_allow = -math.log(1 - allow_loss) / k
a_allow = d_allow * 1e-4 * rho * 1e6
L.add("C5.5", "Condensable mass able to leave the 40 g of materials (CVCM 0.1 %)", m_nm * cvcm * 1e3, "mg",
      "m_nm 40 g, CVCM 0.1 %", "dimensional: g x (-) = g", fmt="{:.0f}")
L.add("C5.6", "Deposit on window, no bake: areal mass", a0, "µg/cm²", "F 0.02, s 1, A 10 cm²",
      "limit F -> 0 gives 0; linear in m, CVCM, F, s", fmt="{:.0f}")
L.add("C5.7", "Deposit thickness, no bake", d0, "µm", "rho 1 g/cm³", "1 µg/cm² = 10 nm at 1 g/cm³", fmt="{:.2f}")
L.add("C5.8", "Transmission loss at 443 nm, no bake", l0 * 100, "%", "k 0.2 /µm", "thin-film limit k·d = 16.0 % (exp form lower)", fmt="{:.1f}")
L.add("C5.9", "Deposit after bake (10 % of condensables left): areal mass", a1, "µg/cm²", "C5.6 x 0.10", "–", fmt="{:.0f}")
L.add("C5.10", "Transmission loss at 443 nm after bake", l1 * 100, "%", "C5.9", "thin-film limit 1.60 %", fmt="{:.2f}")
L.add("C5.11", "Allowable deposit for 2 % loss at 443 nm", a_allow, "µg/cm²", "k 0.2 /µm; allowable 2 % [ASSUMPTION]",
      "d = -ln(0.98)/k = 0.101 µm", fmt="{:.1f}")
L.add("C5.12", "Ratio allowable / after-bake deposit", a_allow / a1, "–", "C5.11 / C5.9", "> 1 passes", fmt="{:.2f}")
# sensitivity to k
ks = [0.05, 0.1, 0.2, 0.5, 1.0]
sens = [(kk, deposit(left=bake_frac, kk=kk)[3] * 100) for kk in ks]
L.add("C5.13", "After-bake loss for k = 0.05/0.1/0.2/0.5/1.0 per µm", " / ".join(f"{v:.2f}" for _, v in sens), "%",
      "C5.9 deposit", "monotonic in k", "calculated")
k_crit = -math.log(1 - allow_loss) / d1
L.add("C5.14", "Absorption coefficient at which the after-bake deposit uses the whole 2 % allowance", k_crit, "1/µm",
      "C5.9", "k_crit x d1 = 0.0202", fmt="{:.2f}")

# ---------------------------------------------------------------- FPA decontamination vs red-high
L.add("C5.15", "FPA decontamination target above the FPA red-high", decon_target - fpa_red_hi, "K",
      "tc_catalog +50 °C; limits 0x0408 red-high 17.5 °C", "manual 03_tcs: the bake 'will breach the red high'", fmt="{:.1f}")
L.add("C5.16", "FPA operating set point (default)", fpa_set, "°C", "tcs.yaml fpa_envelope", "read", "read", fmt="{:.0f}")

# ---------------------------------------------------------------- ESD
C_hbm, R_hbm = 100e-12, 1500.0  # human-body model values used in the chapter
for V in (2000.0, 4000.0, 8000.0):
    E = 0.5 * C_hbm * V**2
    L.add(f"C5.17.{int(V/1000)}", f"HBM discharge at {V/1000:.0f} kV: energy / peak current", f"{E*1e3:.2f} mJ / {V/R_hbm:.2f} A",
          "", "C 100 pF, R 1.5 kΩ", "E = Q V / 2 with Q = C V", "calculated")
L.add("C5.18", "HBM discharge time constant", R_hbm * C_hbm * 1e9, "ns", "RC", "dimensional: Ω·F = s", fmt="{:.0f}")
soc30 = (30.0 - v0) / ((v100 - v0) / 100.0)
L.add("C5.19", "Battery SoC above which the unregulated bus exceeds 30 V", soc30, "%",
      "eps.yaml linear OCV 24.0-33.6 V", "V(62.5 %) = 24.0 + 0.096 x 62.5 = 30.0 V", fmt="{:.1f}")
bus_init = min(bus_cap, v0 + (v100 - v0) * soc_init / 100)
L.add("C5.20", "Bus voltage at the 90 % separation SoC", bus_init, "V", "simulation.yaml eps.initial.soc_pct",
      "below the 33.4 V cap", fmt="{:.2f}")
L.add("C5.21", "Bus voltage range (empty battery to cap)", f"{v0:.1f} – {bus_cap:.1f}", "V", "eps.yaml, BUS_CAP_V", "read", "read")

# ---------------------------------------------------------------- iodine thruster in bake-out and TVAC
# Iodine baseline (docs/compliance/EOSAT1_IODINE_BASELINE.md). Vapour-pressure fit and nominal flow from
# prop.yaml; release rate by the simulator's open-orifice law (flow scaled by P_vap / P_nominal), an UPPER
# BOUND [ASSUMPTION: feed path open to vacuum, unit unheated]: the published unit lets iodine re-solidify
# in the feed path when unheated, so the flight figure should be lower (note §11.2).
import json as _json
from pathlib import Path as _Path
prop = load("subsystems/prop.yaml")
NPT_OP_MAX = 50.0   # unit operating maximum, satsearch listing of the NPT30-I2-1U (-40 to 50 C), read 2026-12-04


def p_iodine_kpa(Tc):
    return math.exp(prop["vapour_a"] - prop["vapour_b_k"] / (Tc + 273.15))


mdot_mg_s = prop["thrust_n"] / (prop["isp_s"] * 9.80665) * 1e6


def release_mg_h(Tc):
    return mdot_mg_s * p_iodine_kpa(Tc) / prop["vapour_nominal_kpa"] * 3600.0


L.add("C5.22", "Iodine thruster operating maximum minus 70 / 60 °C bake", f"{NPT_OP_MAX-LSP_T1:+.0f} / {NPT_OP_MAX-LSP_T2:+.0f}", "K",
      "satsearch NPT30-I2-1U listing: -40 to +50 °C operating; no storage limit listed", "subtraction", "calculated")
L.add("C5.23", "Nominal iodine flow at N1", mdot_mg_s, "mg/s", "prop.yaml thrust_n / (isp_s g0)", "paper: typical 0.07 mg/s", fmt="{:.3f}")
t45_i = t_equiv(45.0)
tv = _json.loads((_Path(__file__).resolve().parent / "ch10_tvac.json").read_text(encoding="utf-8"))
T_hot_res = float(tv["C.T_thruster"]["value"].split("/")[1])
for key, (Tc, hours, what) in {"70": (LSP_T1, LSP_t1, "LSP 70 °C bake"), "60": (LSP_T2, LSP_t2, "LSP 60 °C bake (option a)"),
                                "45": (45.0, t45_i, "45 °C bake, Arrhenius-equivalent duration"),
                                "tvac": (T_hot_res, 1.0, "TVAC two-zone hot plateau, reservoir node (Ch. 10)")}.items():
    pk, r = p_iodine_kpa(Tc), release_mg_h(Tc)
    L.add(f"C5.24.{key}", f"Iodine at {Tc:.1f} °C: vapour pressure / release rate / release over {hours:.1f} h ({what})",
          f"{pk:.3f} kPa / {r:.1f} mg/h / {r*hours:.0f} mg", "", "prop.yaml vapour fit; open-orifice law [ASSUMPTION, upper bound]",
          "fit gives 1.95 kPa at 80 °C (note §7)", "calculated")
L.add("C5.25", "Check: fit at 80 °C", p_iodine_kpa(80.0), "kPa", "prop.yaml vapour_a, vapour_b_k", "note §7 1.95 kPa", fmt="{:.2f}")

# ---------------------------------------------------------------- problem answers
mats = [("A", 0.45, 0.02), ("B", 1.20, 0.05), ("C", 0.80, 0.11), ("D", 0.95, 0.09), ("E", 0.30, 0.01)]
acc = [f"{n}:{'accept' if t <= 1.0 and c <= 0.1 else 'reject'}" for n, t, c in mats]
L.add("P5.1", "Material screening against TML ≤ 1.0 %, CVCM ≤ 0.1 %", ", ".join(acc), "", "problem data", "–", "calculated")
rate, area_cm2, days = 2000.0, math.pi * (3.0 / 2) ** 2, 40   # particles >=5um per m2 per day; 30 mm aperture
n = rate * area_cm2 * 1e-4 * days
L.add("P5.2", "Particles ≥ 5 µm settling on a 30 mm aperture in 40 days at 2000 /m²/day", n, "particles",
      "problem data", "rate x area x time", fmt="{:.0f}")
L.add("P5.2b", "Same with the aperture cover on except for 8 h of access", rate * area_cm2 * 1e-4 * 8 / 24, "particles",
      "problem data", "scales with exposed time", fmt="{:.1f}")
t45 = t_equiv(45.0)
L.add("P5.3", "Bake at 45 °C equivalent to 70 °C/3 h (unit limited to 50 °C)", t45, "h", "C5.2", "x2 per 10 K: 3 x 2^2.5 = 17.0 h", fmt="{:.1f}")
L.add("P5.4", "FPA set point to decontamination target span", decon_target - fpa_set, "K", "C5.15, C5.16", "–", fmt="{:.0f}")
mF, aF, dF, lF = deposit(f=0.05, left=bake_frac)
L.add("P5.7", "After-bake deposit and loss with F = 0.05", f"{aF:.0f} µg/cm² / {lF*100:.2f} %", "", "C5.9 with F 0.05", "scales with F", "calculated")
E8 = 0.5 * C_hbm * 8000**2
L.add("P5.8", "HBM energy at 8 kV relative to 2 kV", E8 / (0.5 * C_hbm * 2000**2), "–", "E ∝ V²", "(8/2)² = 16", fmt="{:.0f}")

L.write("Assumptions are marked in the Inputs column. The molecular-deposit values are a first-order budget for "
        "teaching; P1 owns the optical allowable.")
