"""Appendix B - EOSAT-1 AOCS data sheet, generated from sim/configs/eosat1/.
Writes out/ch92_datasheet.md (Markdown tables) that Appendix B prints verbatim.
Derived values are computed here from the configured inputs; extensions E1-E6
come from EOSAT1_EXTENSIONS.md and are marked [EXTENSION]."""
import math
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]
C = ROOT/"sim/configs/eosat1"
a = yaml.safe_load((C/"subsystems/aocs.yaml").read_text())
g = yaml.safe_load((C/"geometry.yaml").read_text())
pl = yaml.safe_load((C/"subsystems/payload.yaml").read_text())
mc = yaml.safe_load((C/"aocs/aocs_mode_codes.yaml").read_text())
RPM = 2*math.pi/60
L = []
def t(caption, header, rows, src):
    num, _, text = caption.partition(" — ")
    L.append(f"**{num}** — {text}\n")   # brief section 6 caption form (review 2026-12-03)
    L.append("| " + " | ".join(header) + " |")
    L.append("|" + "---|"*len(header))
    for r in rows:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append(f"\n*[Source: {src}]*\n")

mp = a["mass_properties"]; I = np.array(mp["inertia_kgm2"])
ev = np.linalg.eigvalsh(I)
t("Table B.1 — Mass properties.", ["Quantity", "Value", "Unit", "Key"],
  [["Mass (dry, as configured)", mp["mass_kg"], "kg", "aocs.yaml mass_properties.mass_kg"],
   ["Inertia diagonal (stowed)", ", ".join(f"{x:.3f}" for x in np.diag(I)), "kg m²", "mass_properties.inertia_kgm2"],
   ["Products of inertia I_xy, I_xz, I_yz", f"{I[0,1]:.3f}, {I[0,2]:.3f}, {I[1,2]:.3f}", "kg m²", "same"],
   ["Principal moments (derived)", ", ".join(f"{x:.4f}" for x in ev), "kg m²", "eigenvalues"],
   ["Inertia diagonal, wings deployed `[EXTENSION E1]`", "0.43, 0.14, 0.30", "kg m²", "EOSAT1_EXTENSIONS E1"],
   ["Bus envelope", " × ".join(f"{x:.3f}" for x in g["bus"]["size_m"]), "m", "geometry.yaml bus.size_m"]],
  "EOSAT1-CFG; NUMBERS H2")

rw = a["reaction_wheels"]
h = float(rw["rotor_inertia_kgm2"])*rw["max_speed_rpm"]*RPM
hb = float(rw["rotor_inertia_kgm2"])*rw["nominal_speed_rpm"]*RPM
el = math.radians(30); az = math.radians(45)
t("Table B.2 — Reaction wheels (four, pyramid).", ["Quantity", "Value", "Unit", "Key"],
  [["Geometry", "pyramid, azimuth 45/135/225/315°, elevation 30°", "—", "reaction_wheels.geometry; aocs_basic._pyramid_axes"],
   ["Rotor inertia", rw["rotor_inertia_kgm2"], "kg m²", "rotor_inertia_kgm2"],
   ["Speed limit", rw["max_speed_rpm"], "rpm", "max_speed_rpm"],
   ["Bias speed (signs +, −, +, −)", rw["nominal_speed_rpm"], "rpm", "nominal_speed_rpm"],
   ["Desaturation target speed", rw["desaturation_speed_rpm"], "rpm", "desaturation_speed_rpm"],
   ["Torque limit", float(rw["max_torque_nm"])*1e3, "mN m", "max_torque_nm"],
   ["Motor time constant", rw["motor_tau_s"], "s", "motor_tau_s"],
   ["Coulomb friction", rw["coulomb_friction_nm"], "N m", "coulomb_friction_nm"],
   ["Viscous friction", rw["viscous_friction_nm_per_rads"], "N m s rad⁻¹", "viscous_friction_nm_per_rads"],
   ["Capacity per wheel (derived)", f"{h*1e3:.2f}", "mN m s", "I_w ω_max"],
   ["Bias momentum per wheel (derived)", f"{hb*1e3:.2f}", "mN m s", "I_w ω_bias"],
   ["Body envelope X, Y (derived)", f"{4*math.cos(el)*math.cos(az)*h*1e3:.1f}", "mN m s", "4 cos30 cos45 h (NUMBERS H4)"],
   ["Body envelope Z (derived)", f"{4*math.sin(el)*h*1e3:.1f}", "mN m s", "4 sin30 h"],
   ["Manual speed limits yellow / red", "±5000 / ±5500", "rpm", "manual 02_aocs.md §5"],
   ["Imbalance `[EXTENSION E6]`", "to be sourced", "—", "EOSAT1_EXTENSIONS E6"]],
  "EOSAT1-CFG; NUMBERS H4")

m = a["magnetorquers"]; d = m["desaturation"]; cs = m["coarse_sun_mag"]
t("Table B.3 — Magnetorquers and magnetic laws.", ["Quantity", "Value", "Unit", "Key"],
  [["Rods", m["count"], "—", "magnetorquers.count"],
   ["Dipole limit per rod", m["max_dipole_am2"], "A m²", "max_dipole_am2"],
   ["B-dot gain", f"{float(m['bdot_gain_am2_per_tps']):.1e}", "A m² (T s⁻¹)⁻¹", "bdot_gain_am2_per_tps"],
   ["COARSE_SUN rod law k_p / B-dot k / k_d", f"{float(cs['kp_nm']):.1e} / {float(cs['bdot_gain_am2_per_tps']):.1e} / {float(cs['kd_nms']):.1e}", "N m / A m² (T s⁻¹)⁻¹ / N m s", "coarse_sun_mag"],
   ["Desaturation gain", d["gain_per_s"], "s⁻¹", "desaturation.gain_per_s"],
   ["Desaturation deadband", d["deadband_nms"], "N m s", "desaturation.deadband_nms"],
   ["Desaturation timeout", d["timeout_s"], "s", "desaturation.timeout_s"],
   ["Bang-bang dump", d["saturate_rods"], "—", "desaturation.saturate_rods"],
   ["Torque authority at 24.7–49.5 µT (derived)", f"{m['max_dipole_am2']*24.7e-6:.2e} – {m['max_dipole_am2']*49.5e-6:.2e}", "N m", "NUMBERS H5"]],
  "EOSAT1-CFG; NUMBERS H5")

st = a["sensors"]["star_tracker"]; gy = a["sensors"]["gyro"]
rows = [["Star trackers", "2 (ST1 boresight +Z; ST2 (0, 0.707, 0.707))", "—", "geometry.yaml star_trackers"],
        ["NEA cross / about boresight (1σ)", f"{st['nea_cross_arcsec']} / {st['nea_roll_arcsec']}", "arcsec", "sensors.star_tracker"],
        ["Low-frequency bias (1σ per axis)", st["lf_bias_arcsec"], "arcsec", "lf_bias_arcsec"],
        ["Mounting misalignment", st["misalign_arcsec"], "arcsec", "misalign_arcsec"],
        ["Sun exclusion half-angle (configured)", g["star_tracker_sun_exclusion_deg"], "°", "geometry.yaml"],
        ["Sun exclusion, datasheet standard baffle `[EXTENSION E4]`", 45, "°", "MDA-NST; EOSAT1_EXTENSIONS E4"],
        ["Earth exclusion (display constraint)", g["star_tracker_earth_exclusion_deg"], "°", "geometry.yaml"],
        ["Update rate", "1 Hz; 4 samples averaged per 1 s tick in FINE_POINT", "—", "aocs_basic._tick_estimator"],
        ["Gyros", "3 single-axis units (S2 devices 0x0206–0x0208)", "—", "COM-003; manual §2.1"],
        ["Angle random walk", gy["arw_dps_rtsec"], "° s⁻¹ᐟ²", "sensors.gyro.arw_dps_rtsec"],
        ["Bias, Gauss–Markov σ / τ", f"{float(gy['bias_ss_dps']):.1e} / {float(gy['bias_tau_s']):.0f}", "° s⁻¹ / s", "bias_ss_dps, bias_tau_s"],
        ["Bias instability, datasheet `[EXTENSION E5]`", "0.8", "° h⁻¹", "EPSON-G370; E5"],
        ["Per-sample noise floor", gy["noise_dps"], "° s⁻¹", "noise_dps"],
        ["Range", gy["max_rate_dps"], "° s⁻¹", "max_rate_dps"],
        ["Temperature coefficient", gy["tempco_dps_per_k"], "° s⁻¹ K⁻¹", "tempco_dps_per_k"],
        ["Dead-axis ARW (filter)", gy["dead_axis_arw_dps_rtsec"], "° s⁻¹ᐟ²", "dead_axis_arw_dps_rtsec"],
        ["Calibration arc default / min / max / settle", f"{gy['calibration']['duration_s']:.0f} / {gy['calibration']['min_duration_s']:.0f} / {gy['calibration']['max_duration_s']:.0f} / {gy['calibration']['settle_s']:.0f}", "s", "gyro.calibration"],
        ["Calibration rate gate", gy["calibration"]["max_rate_dps"], "° s⁻¹", "gyro.calibration.max_rate_dps"],
        ["Magnetometer", "1, fluxgate on a short boom, single-string", "—", "manual §2.1.1"],
        ["Range / resolution / noise (1σ)", "±60 µT / 10 nT / 50 nT", "—", "manual §2.1.1"],
        ["Coarse sun sensors", "6 cosine heads, one per face (CSS-1 +X … CSS-6 −Z)", "—", "manual §2.1.2"],
        ["GPS receiver", "1, zenith antenna", "—", "manual §2.1"]]
t("Table B.4 — Sensors.", ["Quantity", "Value", "Unit", "Key"], rows, "EOSAT1-CFG; MDA-NST; EPSON-G370")

cm = a["control"]["modes"]
rows = []
names = {int(k): v for k, v in (mc.get("modes", mc) if isinstance(mc, dict) else {}).items()} if False else None
order = ["OFF", "SAFE_BOOT", "DETUMBLE", "COARSE_SUN", "NOMINAL", "FINE_POINT", "SLEW", "DESAT", "ECLIPSE", "INERTIAL"]
for i, k in enumerate(order):
    v = cm[k]
    wn = v.get("omega_n_rad_s"); z = v.get("zeta")
    kp = ", ".join(f"{2*Ii*wn**2:.2e}" for Ii in np.diag(I)) if wn else "—"
    ts = f"{4/(z*wn):.0f}" if wn else "—"
    rows.append([i, k, wn if wn else "—", z if z else "—", kp, ts, v.get("min_dwell_s"), v.get("power_w"), v.get("pointing_sigma_deg", "—")])
t("Table B.5 — Modes and control parameters.", ["Code", "Mode", "ω_n (rad s⁻¹)", "ζ", "K_p diag = 2Iω_n² (N m rad⁻¹, derived)", "2 % settling 4/(ζω_n) (s, derived)", "Min dwell (s)", "Suite power (W)", "Pointing σ (°)"],
  rows, "aocs.yaml control.modes; aocs_mode_codes.yaml. The code applies K_p to the doubled error vector, so each wheel mode runs at sqrt(2) times the configured omega_n and 1/sqrt(2) times zeta (finding S4-DR-16, Chapter 10); the product zeta omega_n, and with it the settling estimate, is unchanged")

tr = a["control"]["transitions"]
t("Table B.6 — Transition guards and other control settings.", ["Quantity", "Value", "Unit", "Key"],
  [[k.replace("_", " "), v, "", f"control.transitions.{k}"] for k, v in tr.items()] +
  [["FINE control deadband", a["attitude_error_deadband_deg"], "°", "attitude_error_deadband_deg"],
   ["Integration step / max sub-steps", f"{a['integration']['h_s']} / {a['integration']['max_substeps']}", "s / —", "integration"],
   ["SECULAR fast path above", a["integration"]["secular_above_speed"], "× real time", "integration.secular_above_speed"],
   ["Autonomous desat entry", "70", "% envelope", "manual §3.1; aocs_basic"],
   ["FDIR: att_error > 5° for 420 s, from phase 6", "→ COARSE_SUN", "—", "fdir.yaml"]],
  "EOSAT1-CFG")

ds = a["disturbances"]
t("Table B.7 — Disturbance model parameters.", ["Quantity", "Value", "Unit", "Key"],
  [["Residual dipole", str(ds["residual_dipole_am2"]), "A m²", "disturbances.residual_dipole_am2"],
   ["|m| (derived)", f"{np.linalg.norm(ds['residual_dipole_am2']):.4f}", "A m²", ""],
   ["Drag area / C_D / cp–cg offset", f"{ds['drag_area_m2']} / {ds['cd']} / {ds['cp_cg_offset_m']}", "m² / — / m", "disturbances"],
   ["SRP area / C_r / arm", f"{ds['srp_area_m2']} / {ds['cr']} / 0.05 (body Y, code)", "m² / — / m", "disturbances; aocs_basic"],
   ["Density (constant)", ds["rho_kgm3"], "kg m⁻³", "disturbances.rho_kgm3 (450 km legacy value)"],
   ["Density cases at 513 km `[EXTENSION E3]`", "NRLMSIS 2.0, F10.7 = 70, 140, 200", "—", "E3; Chapter 4"],
   ["Worst-case torques GG / aero / SRP / dipole (derived)", "0.22 / 0.23 / 0.12 / 0.55", "µN m", "NUMBERS H3"],
   ["Sum / RSS (derived)", "1.12 / 0.65", "µN m", "NUMBERS H3"]],
  "EOSAT1-CFG; NUMBERS H3")

pitch = 5.5e-6; f = 84.5e-3; h_km = 513
ifov = pitch/f
t("Table B.8 — Orbit and payload pointing scale.", ["Quantity", "Value", "Unit", "Key"],
  [["Mean altitude / inclination / LTAN", "513 / 97.39 / about 10:00", "km / ° / h", "orbit.yaml"],
   ["Period (TLE) / orbit rate", "94.49 / 1.1037 × 10⁻³", "min / rad s⁻¹", "NUMBERS H1"],
   ["β range over the year", "−20.8 to −31.2", "°", "O1 NUMBER_LOG"],
   ["Imager boresight", "−Z", "—", "geometry.yaml payload"],
   ["IFOV (derived)", f"{ifov*1e6:.2f} µrad = {ifov*206264.8:.2f}″", "—", "5.5 µm / 84.5 mm (payload.yaml)"],
   ["GSD at 513 km (derived)", f"{h_km*1e3*ifov:.1f}", "m", ""],
   ["Capture gates: total error / rate", "0.05 / 0.005", "° / ° s⁻¹", "activity_types.yaml"],
   ["Knowledge budget (3σ) / typical", "0.05 / 0.015", "°", "manual §7"],
   ["Requirements APE / AKE / RPE `[EXTENSION E2]`", "0.10° / 0.05° / 6.7″ over 8.4 s (3σ, mixed)", "—", "EOSAT1_EXTENSIONS E2"]],
  "EOSAT1-CFG; NUMBERS H1, H8")

out = Path(__file__).parent/"out"/"ch92_datasheet.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print(out); print("\n".join(L)[:1500])
