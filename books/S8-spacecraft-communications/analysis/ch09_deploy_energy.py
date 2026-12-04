"""S8 Ch 9: burn-wire release energy and timing for the EOSAT-1 antennas.

Inputs: ISIS_ANT 2 W deployment power (thermal-knife class); manual 09_leop
ANTENNA_DEPLOY ~60 s and redundant circuit after a 60 s timeout; manual 09_leop
6A wing deployment ~2 A per wing for 30 s; eps.yaml battery 100 Wh, 28.8 V
nominal; CDS Rev 14.1 30 min deployable and 45 min transmitter waits.
"""
import json
from pathlib import Path

P_BURN = 2.0          # W, ISIS_ANT deployment power
T_ATTEMPT = 60.0      # s per attempt (manual 09_leop, ~60 s and 60 s timeout)
N_ATTEMPTS = 2        # primary + redundant circuit
BAT_WH = 100.0        # eps.yaml battery.capacity_wh
V_BAT = 28.8          # eps.yaml nominal
I_WING, T_WING = 2.0, 30.0   # manual 09_leop 6A.1, per wing
R_KNIFE = 5.0         # ohm [ASSUMPTION] heater resistance of a thermal knife / burn resistor
T_DEPLOY_MIN = 30.0   # manual 09_leop: antenna deployment at T+30 min
T_BEACON_MIN = 30.0 + 60.0 / 60 + 10.0 / 60   # deploy ~60 s, BEACON_START ~10 s after confirmation
CDS_DEPLOY_MIN, CDS_TX_MIN = 30.0, 45.0

out = {}
e_att = P_BURN * T_ATTEMPT
out['energy_per_attempt_J'] = e_att
out['energy_worst_J'] = e_att * N_ATTEMPTS
out['energy_worst_Wh'] = e_att * N_ATTEMPTS / 3600
out['fraction_of_battery_pct'] = 100 * e_att * N_ATTEMPTS / 3600 / BAT_WH
e_wing = I_WING * V_BAT * T_WING
out['wing_energy_each_J'] = e_wing
out['antenna_vs_two_wings_ratio'] = e_att * N_ATTEMPTS / (2 * e_wing)
out['knife_current_A'] = (P_BURN / R_KNIFE) ** 0.5
out['knife_voltage_V'] = (P_BURN * R_KNIFE) ** 0.5
out['deploy_time_vs_cds_min'] = T_DEPLOY_MIN - CDS_DEPLOY_MIN
out['first_tx_min'] = T_BEACON_MIN
out['first_tx_short_of_cds_min'] = CDS_TX_MIN - T_BEACON_MIN
Path(__file__).with_name('ch09_deploy_energy.json').write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f'{k:30s} {v:.4g}')
