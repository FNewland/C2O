"""WE15.2 - gyro bias calibration arc (COM-003 step 6) on the simulator model.

Stand-alone AOCSBasicModel, ST1 on, NOMINAL settled 1200 s (COM-003 runs in
wheel-controlled NOMINAL after COM-004, ruling Q16). Case A: healthy unit
(Gauss-Markov bias only). Case B: an injected hardware offset of 0.01 deg/s on
each axis [ASSUMPTION: representative thermal/turn-on offset, 20x the
calibrated residual limit of COM-003 step 9 is 0.005 deg/s]. The calibration is
commanded with the configured 300 s arc (30 s settle). Then the star tracker is
switched off and the estimate coasts on the gyro for 600 s in eclipse (CSS dark), with and without the
calibration (case B), to show what the calibration buys.
Writes out/ch15_gyro_cal.csv (time history of case B).
"""
import csv, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model, make_orbit, att, np, DEG

RAD = 180/math.pi


def settled(seed):
    m = make_model(seed=seed); o = make_orbit(); p = {}
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    for _ in range(1200):
        m.tick(1.0, o, p)
    return m, o, p


def coast(m, o, p, T=600, reset=False):
    if reset:                      # filter re-initialised (reboot / safe mode)
        m._ekf.b = np.zeros(3)
    m.handle_command({"command": "st_power", "unit": 1, "on": False})
    oe = make_orbit(in_eclipse=True)   # gyro-only: CSS dark, as the sim's own test
    for _ in range(T):
        m.tick(1.0, oe, p)
    return att.quat_angle_deg(m._ekf.q, np.array(m._state.q_true))


def case(bias, calibrate, seed=42, log=None, reset=False):
    m, o, p = settled(seed)
    s = m._state
    if bias:
        m.inject_failure("gyro_bias", axis="all", bias=bias)
        for _ in range(60):
            m.tick(1.0, o, p)
    pre_resid = float(np.linalg.norm(m._gyro_bias_residual(s)))
    out = dict(pre_resid=pre_resid)
    if calibrate:
        r = m.handle_command({"command": "gyro_calibration", "action": 0, "duration_s": 300})
        out["accepted"] = r.get("success")
        for i in range(330):
            m.tick(1.0, o, p)
            if log is not None:
                log.append((i+1, s.gyro_cal_state, s.gyro_cal_progress,
                            *(np.asarray(m._ekf.b)*RAD), s.knowledge_err_3sig_deg))
        out.update(state=s.gyro_cal_state, result=s.gyro_cal_result,
                   comp=list(s.gyro_cal_comp),
                   post_resid=float(np.linalg.norm(m._gyro_bias_residual(s))),
                   kn3=s.knowledge_err_3sig_deg)
    out["coast_err_deg"] = coast(m, o, p, reset=reset)
    return out


if __name__ == "__main__":
    log = []
    A = case(0.0, True)
    B = case(0.01, True, log=log)
    C = case(0.01, False)
    Br = case(0.01, True, reset=True)
    Cr = case(0.01, False, reset=True)
    print("case A healthy:", A)
    print("case B 0.01 deg/s per axis, calibrated:", B)
    print("case C 0.01 deg/s per axis, not calibrated:", C)
    print("case B with filter bias reset before coast:", Br["coast_err_deg"])
    print("case C with filter bias reset before coast:", Cr["coast_err_deg"])
    print(f"case A |compensation| = {np.linalg.norm(A['comp']):.2e} deg/s")
    print("case B per-axis estimate error % =", [round(100*(c/0.01-1), 2) for c in B["comp"]])
    print(f"injected |b| = {0.01*math.sqrt(3):.5f} deg/s; |b| x 600 s = {0.01*math.sqrt(3)*600:.2f} deg")
    with (Path(__file__).parent/"out"/"ch15_gyro_cal.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["t_s", "state", "progress", "bx_dps", "by_dps", "bz_dps", "kn3_deg"])
        w.writerows(log)
