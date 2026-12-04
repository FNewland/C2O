#!/usr/bin/env python3
"""D3 Chapter 6 problem answers: six-face hand sector analysis and a tungsten spot shield."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "ch06_dose_depth.out.json").read_text())
s = json.loads((HERE / "ch06_sector.out.json").read_text())
xg = np.array(d["3yr_0.95"]["grid_mm"]) / 10 * 2.70
Dg = np.array(d["3yr_0.95"]["grid_total"])
D = lambda x: float(np.exp(np.interp(np.log(x), np.log(xg), np.log(Dg))))


def omega_rect(a, b, dist):
    """Solid angle of an a x b rectangle seen from a point on its axis at distance dist."""
    return 4 * np.arcsin(a * b / np.sqrt((a**2 + 4 * dist**2) * (b**2 + 4 * dist**2)))


HX, HY, HZ = 0.050, 0.113, 0.183
faces = {"x": (2 * HY, 2 * HZ, HX), "y": (2 * HX, 2 * HZ, HY), "z": (2 * HX, 2 * HY, HZ)}
sig = s["face_sigma_g_cm2"]
res = {}
tot_om = 0
dose = 0
for ax, (a, b, dist) in faces.items():
    om = omega_rect(a, b, dist)
    for sgn in ("p", "m"):
        frac = om / (4 * np.pi)
        tot_om += frac
        dose += frac * D(sig[sgn + ax])
        res[sgn + ax] = {"omega_frac": frac, "dose_rad": frac * D(sig[sgn + ax])}
res["sum_omega_frac"] = tot_om
res["six_face_dose_rad"] = dose
res["ray_trace_walls_only_rad"] = s["3yr_0.95"]["walls_only_rad"]
# tungsten spot shield on a part under the +X panel (semi-infinite slab), 0.5 mm W = 0.965 g/cm^2
slab = np.array(d["3yr_0.95"]["slab_semi"])
mm = np.array(d["mm"])
xs = mm / 10 * 2.70
Ds = lambda x: float(np.exp(np.interp(np.log(x), np.log(xs), np.log(slab))))
res["spot_W"] = {"panel_only_rad": Ds(sig["px"]), "with_0.5mm_W_rad": Ds(sig["px"] + 0.965),
                 "mass_g_20x20mm": 0.05 * 2.0 * 2.0 * 19.3}
res["spot_W"]["reduction_factor"] = res["spot_W"]["panel_only_rad"] / res["spot_W"]["with_0.5mm_W_rad"]
(HERE / "ch06_problems.out.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, v)
