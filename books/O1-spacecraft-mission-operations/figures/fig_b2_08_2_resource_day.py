"""Figure 8.2 — Resource timeline for one EOSAT-1 routine day (Chapter 8 §8.3.7).
A real run of the simulator's own planner (sim/packages/smo-planner, unmodified):
the standard_plans.yaml template nominal_ops_day instantiated at the orbit.yaml
epoch on contacts from the repository propagator (24 h, 10 s step) and the
planner's own ground track; battery state of charge from
BudgetTracker.compute_power_budget (the planning model, conservative, starting
from its configured 80 %), data from compute_data_budget. Eclipses from the
propagator's umbra flag."""
import sys
from b2_common import *

for pkg in ("smo-planner", "smo-simulator"):
    sys.path.insert(0, str(ROOT / "sim" / "packages" / pkg / "src"))
import logging
logging.disable(logging.WARNING)
from smo_planner.server import PlannerServer                       # noqa: E402
from smo_planner.plan_templates import load_standard_plans, instantiate_template  # noqa: E402
from smo_planner.orbit_planner import OrbitPlanner                  # noqa: E402
from smo_common.orbit.propagator import OrbitPropagator             # noqa: E402

NAME = "fig_b2_08_2_resource_day"
orbit = load_yaml("orbit.yaml")
t0 = iso(orbit["t0_epoch"].replace("Z", "+00:00"))
srv = PlannerServer(CFG, http_port=0, time_source="real")
prop = OrbitPropagator(srv._tle1, srv._tle2, ground_stations=srv._gs_list, earth_radius_km=srv._earth_r)
prop.reset(t0)
contacts = prop.contact_windows(duration_s=24 * 3600, step_s=10)
track = OrbitPlanner(prop).predict_ground_track(t0, duration_hours=24.5,
                                                step_s=float(srv.planner_cfg.horizons.ground_track_step_s))
srv._contacts_cache, srv._ground_track_cache = contacts, track
srv._get_now = lambda: t0
tpl = next(t for t in load_standard_plans(CFG / "planning" / "standard_plans.yaml").templates
           if t.id == "nominal_ops_day")
specs, _ = instantiate_template(tpl, t0, contacts=contacts, ground_track=track, activity_types=srv._activity_types)
for sp in specs:
    srv._scheduler.add_activity(sp["name"], sp["start_time"], **sp["extras"])
sched = srv._scheduler.get_schedule()
tracker = srv._make_budget_tracker(ground_track=track)
pb = tracker.compute_power_budget()
db = tracker.compute_data_budget()
assert pb["computable"]

hr = lambda s: (iso(s) - t0).total_seconds() / 3600
# eclipses
p2, _, _ = propagator()
ecl, prev = [], False
for k in range(0, 24 * 3600 + 10, 20):
    e = p2.propagate_to(t0 + timedelta(seconds=k)).in_eclipse
    if e and not prev:
        st = k
    if prev and not e:
        ecl.append((st / 3600, k / 3600))
    prev = e

fig = plt.figure(figsize=(W, 4.35))
axs = [fig.add_axes([0.16, 0.80, 0.80, 0.14]), fig.add_axes([0.16, 0.56, 0.80, 0.20]),
       fig.add_axes([0.16, 0.33, 0.80, 0.19]), fig.add_axes([0.16, 0.12, 0.80, 0.16])]
for a in axs:
    a.set_xlim(0, 24)
    a.grid(False)
    a.tick_params(labelsize=FS_SMALL)
for a in axs[:3]:
    a.set_xticklabels([])
# --- top band: eclipse + contacts
a = axs[0]
for x0_, x1_ in ecl:
    a.add_patch(Rectangle((x0_, 1.1), x1_ - x0_, 0.8, facecolor=INK, edgecolor="none"))
for c in contacts:
    a.add_patch(Rectangle((hr(c["aos"]), 0.1), hr(c["los"]) - hr(c["aos"]), 0.8, facecolor=BLUE, edgecolor="none"))
a.set_ylim(0, 2)
a.set_yticks([0.5, 1.5])
a.set_yticklabels(["contacts", "eclipse"])
a.tick_params(axis="y", length=0)
a.spines["left"].set_visible(False)
# --- activities
a = axs[1]
rows = {"imaging_pass": (2, ORANGE, "imaging"), "calibration": (1, PURPLE, "calibration"),
        "data_dump": (0, GREEN, "dump (HIGH)"), "housekeeping_collection": (1, GREY, "HK")}
for act in sched:
    r, col, _ = rows.get(act["name"], (1, GREY, ""))
    s_ = hr(act["start_time"])
    a.add_patch(Rectangle((s_, r + 0.15), max(act["duration_s"] / 3600, 0.08), 0.7, facecolor=col,
                          edgecolor=col))
a.set_ylim(0, 3)
a.set_yticks([0.5, 1.5, 2.5])
a.set_yticklabels(["dumps", "cal. / HK", "imaging"])
a.tick_params(axis="y", length=0)
a.spines["left"].set_visible(False)
# --- SoC (planner model)
a = axs[2]
xs_, ys_ = [], []
for pp in pb["pass_predictions"]:
    xs_ += [hr(pp["aos"]), hr(pp["los"])]
    ys_ += [pp["soc_at_aos"], pp["soc_at_los"]]
a.plot(xs_, ys_, color=BLUE, lw=1.3)
a.set_ylim(min(ys_) - 8, 104)
a.set_ylabel("SoC (%)", fontsize=FS_SMALL)
a.text(23.8, min(ys_) - 6, "planning model (conservative), from 80 %", fontsize=FS_SMALL, ha="right", va="bottom",
       color=GREY, style="italic")
# --- store fill in images
a = axs[3]
events = []
for act in sched:
    if act["name"] == "imaging_pass":
        events.append((hr(act["start_time"]) + act["duration_s"] / 3600, +1))
img_mb = float(db["image_size_mb"])
for pdl in db["pass_downlink"]:
    if pdl.get("dump_scheduled") and pdl.get("planned_dump_mb", 0) >= img_mb - 1e-6:
        events.append((hr(pdl["aos"]), -1))
events.sort()
t_, n_ = [0.0], [0]
for t, d in events:
    t_ += [t, t]
    n_ += [n_[-1], max(n_[-1] + d, 0)]
t_.append(24)
n_.append(n_[-1])
a.plot(t_, n_, color=ORANGE, lw=1.4)
a.set_ylim(-0.2, max(n_) + 0.8)
a.set_yticks(range(0, max(n_) + 1))
a.set_ylabel("Images\nstored", fontsize=FS_SMALL)
a.set_xticks(range(0, 25, 3))
a.set_xlabel("Hours from epoch (20 Aug 2026 12:00 UTC)", fontsize=FS_SMALL)
fig.text(0.16, 0.965, f"Planner run: template nominal_ops_day; {len(contacts)} contacts, "
         f"{sum(1 for s in sched if s['name'] == 'data_dump')} dumps booked",
         fontsize=FS_SMALL, ha="left", va="center", color=GREY, style="italic")
save(fig, NAME)
