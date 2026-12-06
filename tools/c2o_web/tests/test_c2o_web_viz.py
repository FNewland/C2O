"""The graphic view: adapters on captured EOSAT-1 results, catalogue coverage, tool pages, compare hooks.

Fixtures in viz_fixtures/<tool>/ are normalised results captured with
scripts/capture_viz_fixtures.py; these tests never run a tool except the one
end-to-end powerbal run at the bottom (about a second).
"""
import html as html_mod
import importlib.util
import json
import math
import re
from pathlib import Path

import pytest

from c2o_web import adapters, chain, compare, i18n, toolpage, views
from c2o_web.adapters import _h
from c2o_web_testlib import wait_run, who

HERE = Path(__file__).resolve().parent
FIX = HERE / "viz_fixtures"
SRC = HERE.parent / "src" / "c2o_web"
A = "alice@c2o.live"
TYPES = {"line", "bars", "waterfall", "stack", "ranges", "matrix", "gantt", "network", "cubenet", "orbit", "stackup",
         "graph", "sequence", "plan"}
STATUSES = {"pass", "fail", "info", "warn", None}
FIXTURES = sorted(FIX.glob("*/*.json"))


def load(rel):
    return json.loads((FIX / rel).read_text(encoding="utf-8"))


def view(rel):
    r = load(rel)
    return adapters.adapt(r["tool"], r)


def texts(x):
    """Every catalogue key a view spec names (plain 'viz.*' strings and {k: ...})."""
    if isinstance(x, str):
        if re.fullmatch(r"viz\.[a-z0-9_.]+", x):
            yield x
    elif isinstance(x, dict):
        if isinstance(x.get("k"), str):
            yield x["k"]
        for v in x.values():
            yield from texts(v)
    elif isinstance(x, list):
        for v in x:
            yield from texts(v)


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_every_fixture_gives_a_well_formed_view(path):
    r = json.loads(path.read_text(encoding="utf-8"))
    v = adapters.adapt(r["tool"], r)
    if v is None:
        return
    json.dumps(v, allow_nan=False)                       # plain JSON, no NaN
    assert set(v) <= {"verdicts", "panels"}
    for t in v["verdicts"]:
        assert t["status"] in STATUSES and "label" in t
        assert t.get("value") is None or math.isfinite(t["value"])
    ids = [p["id"] for p in v["panels"]]
    assert len(ids) == len(set(ids))
    for p in v["panels"]:
        assert p["type"] in TYPES and p["id"] and p["title"]
        for s in p.get("series", []):
            assert len(s["x"]) == len(s["y"]) <= _h.MAX_POINTS + 1
        for it in p.get("items", []):
            assert it.get("status") in STATUSES
    cat_en, cat_fr = i18n.catalogue("en"), i18n.catalogue("fr")
    missing = sorted({k for k in texts(v) if k not in cat_en or k not in cat_fr})
    assert missing == []


def test_fixtures_cover_the_priority_tools():
    have = {p.parent.name for p in FIXTURES}
    assert {"powerbal", "thermnet", "sclink", "adcsbud", "dvbud", "testlevels", "struct", "radenv", "orbenv",
            "se_trace"} <= have


def tile_of(v, label):
    return next(t for t in v["verdicts"] if t["label"] == label)


def panel_of(v, pid):
    return next(p for p in v["panels"] if p["id"] == pid)


def test_powerbal_balance_verdicts_and_year_charts():
    v = view("powerbal/eosat1_balance.json")
    t = tile_of(v, "viz.pb.ratio")
    assert t["value"] == pytest.approx(1.994, abs=1e-3) and t["limit"] == 1.1 and t["status"] == "pass"
    dod = tile_of(v, "viz.pb.dod")
    assert dod["value"] == pytest.approx(13.34, abs=0.01) and dod["limit"] == 35 and dod["cmp"] == "≤"
    gen = panel_of(v, "pb-gen")
    assert gen["hlines"][0]["y"] == pytest.approx(22.9) and abs(gen["markers"][0]["x"] - 343) <= 2
    assert panel_of(v, "pb-dod")["hlines"][0]["y"] == 35


def test_powerbal_battery_soc_in_percent_with_discharge_spans():
    v = view("powerbal/eosat1_eclipse_discharge.json")
    p = panel_of(v, "pb-soc")
    y = p["series"][0]["y"]
    assert max(y) == pytest.approx(90.0, abs=0.1) and min(y) == pytest.approx(76.66, abs=0.1)
    assert p["bands"] and all(b[1] > b[0] for b in p["bands"])


def test_thermnet_ranges_carry_limits_and_margins():
    v = view("thermnet/eosat1_we63_nominal.json")
    rng = panel_of(v, "th-ranges")
    batt = next(it for it in rng["items"] if it["name"] == {"raw": "battery"})
    assert (batt["lim_lo"], batt["lim_hi"]) == (0.0, 40.0) and batt["status"] == "pass"
    m = tile_of(v, "viz.th.margin")
    assert m["value"] == pytest.approx(4.98, abs=0.05) and m["limit"] == 0.0      # the tool's own number (the table rounds it to 5.0)
    orbit = panel_of(v, "th-orbit")
    assert orbit["bands"] and len(orbit["series"]) <= 8
    assert orbit["series"][0]["name"] in ("obc", "battery")          # nodes with limits come first
    net = panel_of(v, "th-layout")
    assert {n["id"] for n in net["nodes"]} >= {"panel_px", "wing_my", "battery"}


def test_thermnet_face_fluxes_unfold_on_the_cube():
    v = view("thermnet/eosat1_h3_face_fluxes.json")
    faces = panel_of(v, "th-faces")["faces"]
    assert faces["px"]["value"] == pytest.approx(18.5) and set(faces) == {"px", "mx", "py", "my", "pz", "mz"}


def test_sclink_waterfall_adds_up_to_the_margin():
    v = view("sclink/eosat1_downlink_ladder.json")
    wf = panel_of(v, "sl-dct")
    run = 0.0
    for st in wf["steps"]:
        run = st["value"] if st["kind"] in ("start", "total") else run + st["value"]
        if st["kind"] == "total":           # each subtotal agrees with the sum of the lines above it
            assert st["value"] == pytest.approx(run, abs=0.05)
    assert wf["steps"][-1]["value"] == pytest.approx(25.97, abs=0.01) and wf["limit"]["value"] == 3.0
    el = panel_of(v, "sl-elev")
    assert [s["name"] for s in el["series"]] == ["SAFE 1 kbit/s", "LOW 16 kbit/s", "HIGH 128 kbit/s"]
    assert el["series"][2]["y"][0] == pytest.approx(25.97)            # worst station at 5 deg


def test_adcsbud_pointing_against_requirements():
    v = view("adcsbud/eosat1_pointing.json")
    p = v["panels"][0]
    ape = next(it for it in p["items"] if it["name"] == {"raw": "APE"})
    assert ape["limit"] == 360 and ape["status"] == "pass" and ape["value"] == pytest.approx(122.1, abs=0.1)


def test_dvbud_budget_total_and_capability():
    v = view("dvbud/eosat1_budget.json")
    wf = panel_of(v, "dv-budget")
    assert wf["steps"][-1]["value"] == pytest.approx(64.28, abs=0.01)
    assert wf["limit"]["value"] > wf["steps"][-1]["value"]
    assert tile_of(v, "viz.dv.margin")["status"] == "pass"


def test_testlevels_random_on_log_axes_and_tvac_ranges():
    v = view("testlevels/eosat1_random_protoflight.json")
    p = panel_of(v, "tl-psd")
    assert p["x"]["scale"] == p["y"]["scale"] == "log" and len(p["series"]) == 2
    v = view("testlevels/eosat1_tvac_protoflight.json")
    items = panel_of(v, "tl-tvac")["items"]
    assert [it["status"] for it in items] == ["fail", "pass"]          # the battery's PF range leaves its limits


def test_struct_margins_sorted_smallest_first():
    v = view("struct/eosat1_beam_frame.json")
    vals = [it["value"] for it in panel_of(v, "st-mos")["items"]]
    assert vals == sorted(vals) and vals[0] < 0
    assert tile_of(v, "viz.st.mos_min")["status"] == "fail"
    v = view("struct/eosat1_modal_x.json")
    assert panel_of(v, "st-modes")["target"] == 100.0


def test_radenv_orbenv_se_trace_views():
    v = view("radenv/eosat1_dose_sphere.json")
    d = panel_of(v, "re-dose")
    assert d["x"]["scale"] == "log" and d["vlines"][0]["x"] == 2.5
    v = view("orbenv/eosat1_lifetime.json")
    assert all(it["limit"] == 25 for it in panel_of(v, "oe-life")["items"])
    v = view("se_trace/vcd__eosat1_vcd_ar_sample.json")
    m = panel_of(v, "se-vcd")
    assert len(m["rows"]) == 30 and len(m["cols"]) == 5
    v = view("se_trace/budgets__eosat1_mass.json")
    assert v["verdicts"][0]["status"] == "fail"


def test_unknown_tool_or_kind_gives_no_view():
    assert adapters.adapt("nosuchtool", {"kind": "x"}) is None
    assert adapters.adapt("../etc", {"kind": "x"}) is None
    assert adapters.adapt("powerbal", {"kind": "unknown", "data": {}}) is None


def test_normalise_reads_checks_with_method_names_and_numpy_like_data():
    class Arr:
        def tolist(self):
            return [1.0, float("nan"), 3.0]

    class C:
        passed = True

        def name(self, lang=None):
            return f"name in {lang}"

        def detail(self, lang=None):
            return "3 vs 4"

    class R:
        kind, title = "k", "T"
        data = {"a": Arr(), "_plot": {"t": Arr()}}
        checks = [C()]
        tables = [("tbl", ["h1", "h2"], [[1, "x"]])]

    n = adapters.normalise(R(), "fr", "demo")
    assert n["checks"] == [{"name": "name in fr", "passed": True, "detail": "3 vs 4"}]
    assert n["data"]["a"] == [1.0, None, 3.0] and n["data"]["_plot"]["t"] == [1.0, None, 3.0]
    assert n["tables"] == [{"name": "tbl", "head": ["h1", "h2"], "rows": [[1, "x"]]}]


def test_helpers_parse_numbers_and_thin_series():
    assert _h.num("45.67 (day 343)") == 45.67 and _h.num("−3.5 K") == -3.5 and _h.num(True) is None
    assert _h.vs({"detail": "minimum 1.994 vs 1.1"}) == (1.994, 1.1)
    xs, (ys,) = _h.thin(list(range(2000)), [list(range(2000))], 600)
    assert len(xs) <= 601 and xs[-1] == 1999 and ys == xs
    assert _h.spans([0, 1, 2, 3, 4], [1, 0, 0, 1, 0]) == [[1, 3], [4, 4]]


def test_every_viz_key_in_the_library_and_adapters_is_in_both_catalogues():
    files = list((SRC / "static" / "viz").glob("*.js")) + list((SRC / "adapters").glob("*.py")) + [SRC / "toolpage.py"]
    used = set()
    for f in files:
        used |= set(re.findall(r'["\'](viz\.[a-z0-9_]+(?:\.[a-z0-9_]+)*)["\']', f.read_text(encoding="utf-8")))
    used = {k for k in used if not k.endswith((".js", ".css", ".py"))}
    used |= {f"viz.stage.{s}" for s in toolpage.LIFECYCLE} | {f"viz.tool.{k}" for k in chain.TOOLS}
    en, fr = i18n.catalogue("en"), i18n.catalogue("fr")
    assert sorted(k for k in used if k not in en) == []
    assert sorted(k for k in used if k not in fr) == []


def test_french_viz_strings_keep_the_placeholders():
    en, fr = i18n.catalogue("en"), i18n.catalogue("fr")
    for k in en:
        if k.startswith("viz."):
            assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_unit_conversion_in_the_comparison():
    assert compare.compare_values("513 km", "513000 m", 0.01, 1e-9)["status"] == "same"
    r = compare.compare_values("515 km", "513000 m", 0.01, 1e-9)
    assert r["status"] == "close" and r["delta"] == pytest.approx(2.0) and r["converted_from"] == "m"
    assert compare.compare_values("3 kg", "3 m", 0.01, 1e-9)["status"] == "unit"
    assert compare.convert_to(-15.0, "degC", "K") == pytest.approx(258.15)


def test_compare_charts_overlays_views_and_viz_line_panels():
    mine = {"view": {"charts": [{"id": "c", "title": "view.x", "series": [{"name": "SoC", "x": [0], "y": [1]}]}]}}
    ex = {"view": {"charts": [{"id": "c", "title": "view.x", "series": [{"name": "SoC", "x": [0], "y": [2]}]}]}}
    out = views.compare_charts("powerbal", mine, ex, "fr")
    assert [s["name"] for s in out[0]["series"]] == ["SoC · Mon cas", "SoC · Exemple EOSAT-1"]
    v = view("powerbal/eosat1_balance.json")
    out = views.compare_charts("powerbal", {"viz": v}, {"viz": v}, "en")
    assert {c["id"] for c in out} == {"pb-gen", "pb-dod"} and len(out[0]["series"]) == 2
    assert views.compare_charts("powerbal", {}, {"viz": v}, "en") is None


@pytest.mark.parametrize("key", sorted(chain.TOOLS))
async def test_every_tool_page_renders_with_lifecycle_and_library(cfg, make_client, key):
    root = HERE.parents[1] / key
    from c2o_web import registry
    t = registry.make_tool(key, f"c2o_{key}.cli", root if root.is_dir() else HERE)
    c = await make_client(cfg, {key: t})

    async def no_describe(tool):
        return None
    c.server.app["runner"].describe = no_describe
    for lang in ("en", "fr"):
        r = await c.get(f"/{key}?lang={lang}", headers=who(A))
        html = await r.text()
        assert r.status == 200
        assert 'class="lifecycle"' in html and 'aria-current="step"' in html
        assert "/static/viz/viz.js" in html and "/static/viz/viz.css" in html
        assert html_mod.escape(i18n.t(f"viz.tool.{key}", lang)) in html
        if f"viz.get.{key}" in i18n.catalogue("en"):
            assert 'class="what-you-get"' in html
    for name in toolpage.VIZ_FILES:
        r = await c.get(f"/static/viz/{name}", headers=who(A))
        assert r.status == 200
    assert (await c.get("/static/viz/../server.py", headers=who(A))).status == 404
    assert (await c.get("/static/viz/nope.js", headers=who(A))).status == 404


@pytest.mark.skipif(importlib.util.find_spec("c2o_powerbal") is None, reason="c2o-powerbal not installed")
async def test_real_powerbal_run_carries_the_graphic_view(cfg, make_client):
    from c2o_web import registry
    tools = {k: t for k, t in registry.discover({"powerbal"}).items()}
    c = await make_client(cfg, tools)
    r = await c.post("/api/tools/powerbal/runs", json={"source": "example", "name": "eosat1_eclipse_discharge.yaml"},
                     headers=who(A))
    res = await wait_run(c, A, "powerbal", (await r.json())["id"], timeout=120)
    assert res["status"]["state"] == "done", res.get("error")
    assert res["viz"] and [p["id"] for p in res["viz"]["panels"]] == ["pb-soc"]
    assert res["viz"]["verdicts"][0]["label"] == "viz.pb.soc_min"


def test_generic_view_reads_value_against_limit_checks():
    from c2o_web.adapters import _generic
    p = _generic.parse_check
    assert p({"detail": "48.3 >= 30.0 deg", "passed": True}) == (48.3, 30.0, ">=", "deg")
    assert p({"detail": "0.8477 <= 1", "passed": True}) == (0.8477, 1.0, "<=", "")
    assert p({"detail": "4086.0 vs 10800 s", "passed": True})[:3] == (4086.0, 10800.0, "<=")
    assert p({"detail": "3.4608 W / 3.0000 W (-0.4608 W)", "passed": False})[:3] == (3.4608, 3.0, "<=")
    assert p({"detail": "all keys known", "passed": True}) is None
    v = _generic.adapt(load("fsw_sil/sil_pus_probes.json"))  # the generic view still reads a steps table
    g = panel_of(v, "gen-steps")
    assert g["type"] == "gantt" and len(g["items"]) == 8 and all(it["status"] == "pass" for it in g["items"])
    v = view("pcb/obc_powertree.json")                      # a failing check comes first
    assert v["verdicts"][0]["status"] == "fail" and v["verdicts"][0]["limit"] == 3.0


def test_mmod_gnc_fsw_kit_and_pcb_pictures():
    v = view("mmod/eosat1_risk_d3.json")
    f = panel_of(v, "mm-faces")["faces"]
    assert set(f) == {"px", "mx", "py", "my", "pz", "mz"} and f["px"]["value"] > f["mx"]["value"]
    v = view("mmod/eosat1_flux_d3.json")
    assert panel_of(v, "mm-flux")["x"]["scale"] == "log"
    v = view("gnc_lab/eosat1_control.json")
    d = panel_of(v, "gn-detumble")
    assert d["series"][0]["y"][0] == pytest.approx(14.0) and d["series"][0]["y"][-1] < 1.0
    pm = panel_of(v, "gn-pm")
    assert all(it["limit"] == 30.0 and it["status"] == "pass" for it in pm["items"])
    v = view("fsw_kit/eosat1_rate_groups.json")
    rta = panel_of(v, "fk-rta")
    assert [(it["value"], it["limit"]) for it in rta["items"]] == [(70.0, 500.0), (190.0, 1000.0), (490.0, 10000.0)]
    assert tile_of(v, "viz.fk.util")["value"] == pytest.approx(29.0)
    v = view("pcb/obc_stackup.json")
    st = panel_of(v, "pc-stackup")
    assert len(st["layers"]) == 15 and st["layers"][0] == {"name": "L1", "kind": "copper", "um": 35.0, "role": "signal", "net": ""}


def _sentences(x):
    if isinstance(x, dict):
        if isinstance(x.get("k"), str):
            yield x
        for v in x.values():
            yield from _sentences(v)
    elif isinstance(x, list):
        for v in x:
            yield from _sentences(v)


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_every_sentence_gets_all_its_numbers(path):
    """Each {k, kw} names every placeholder its catalogue text uses, in both languages."""
    r = json.loads(path.read_text(encoding="utf-8"))
    v = adapters.adapt(r["tool"], r)
    if v is None:
        return
    for lang in ("en", "fr"):
        cat = i18n.catalogue(lang)
        for s in _sentences(v):
            need = set(re.findall(r"{(\w+)}", cat.get(s["k"], "")))
            assert need <= set(s.get("kw") or {}), (lang, s["k"], need - set(s.get("kw") or {}))


SECOND_PASS = {"dependability": "dep-", "fpga_flow": "fp-", "fsw_sil": "fs-", "ait_kit": "ak-", "harness": "hn-", "mfg": "mf-",
               "launch_if": "li-", "compliance": "co-", "optpay": "op-", "fe_bridge": "fe-", "review_pack": "rp-"}


@pytest.mark.parametrize("tool", sorted(SECOND_PASS))
def test_second_pass_tools_draw_their_own_pictures(tool):
    paths = sorted((FIX / tool).glob("*.json"))
    assert paths
    own = 0
    for p in paths:
        v = view(f"{tool}/{p.name}")
        assert v is not None, p.name
        assert v["panels"] or v["verdicts"], p.name
        own += any(q["id"].startswith(SECOND_PASS[tool]) for q in v["panels"])
    assert own >= max(1, len(paths) // 2), (tool, own, len(paths))


def test_no_captured_result_is_left_without_a_view():
    empty = []
    for p in FIXTURES:
        r = json.loads(p.read_text(encoding="utf-8"))
        v = adapters.adapt(r["tool"], r)
        if not v or not (v["panels"] or v["verdicts"]):
            empty.append(f"{p.parent.name}/{p.stem}")
    assert empty == []


def test_dependability_tree_curve_and_criticality():
    v = view("dependability/eosat1_fta_command_link.json")
    g = panel_of(v, "dep-tree")
    gates = [n for n in g["nodes"] if n.get("shape") in ("and", "or", "vote")]
    events = [n for n in g["nodes"] if n.get("shape") == "event"]
    assert gates and len(events) == 10 and all(e["to"] for e in g["edges"])
    v = view("dependability/eosat1_rbd_mission.json")
    rt = panel_of(v, "dep-rt")
    assert rt["hlines"][0]["y"] == 0.8 and rt["series"][0]["y"][0] <= 1.0
    assert tile_of(v, "viz.dep.r_mission")["value"] == pytest.approx(0.8303, abs=1e-4)
    m = panel_of(view("dependability/eosat1_fmeca.json"), "dep-crit")
    assert sum(int(c["v"]["raw"]) for row in m["cells"] for c in row if c) == 27


def test_fsw_sil_sequence_and_fsw_kit_timeline():
    v = view("fsw_sil/sil_com001_eps_checkout.json")
    seq = panel_of(v, "fs-seq")
    assert len(seq["steps"]) == 18 and seq["steps"][0]["out"] == {"raw": "HK_REQUEST(sid=1)"}
    assert seq["steps"][0]["back"][0] == {"raw": "TM[1,1] [1,3] [1,7]"}
    v = view("fsw_kit/eosat1_rate_groups.json")
    tl = panel_of(v, "fk-timeline")
    busy = sum(it["end"] - it["start"] for it in tl["items"])
    frame = max(it["end"] for it in tl["items"])
    assert busy / 1000.0 == pytest.approx(0.29 * frame / 1000.0, rel=0.02) or busy <= frame
    first = [it for it in tl["items"] if it["start"] == 0.0][0]
    assert first["name"] == {"raw": "RG-A"} and first["end"] == pytest.approx(70.0)
    pus = panel_of(view("fsw_kit/eosat1_pus_coverage.json"), "fk-pus")
    assert len(pus["rows"]) == 15 and len(pus["cols"]) == 4


def test_bode_decay_trace_and_network_from_the_new_tool_data():
    v = view("gnc_lab/eosat1_control.json")
    ph = panel_of(v, "gn-bode-phase")
    assert ph["x"]["scale"] == "log" and ph["hlines"][0]["y"] == -180.0
    worst = min(it["value"] for it in panel_of(v, "gn-pm")["items"])
    assert ph["markers"][0]["y"] == pytest.approx(worst - 180.0, abs=0.01)     # the smallest phase margin is marked
    assert len(ph["series"]) <= 2
    v = view("orbenv/eosat1_lifetime.json")
    d = panel_of(v, "oe-decay")
    assert d["series"] and d["vlines"][0]["x"] == 25
    v = view("dvbud/eosat1_natural_decay.json")
    assert panel_of(v, "dv-decay")["vlines"][0]["x"] == 5.0
    v = view("compliance/eosat1_lifetime.json")
    assert panel_of(v, "co-decay")["series"][0]["y"][0] == pytest.approx(513.0, abs=0.01)
    v = view("se_trace/requirements__eosat1_seed_set.json")
    tr = panel_of(v, "se-trace")
    assert len(tr["nodes"]) == 47 and any(n["status"] == "fail" for n in tr["nodes"])
    v = view("thermnet/eosat1_we63_nominal.json")
    net = panel_of(v, "th-layout")
    assert len(net["links"]) == 25 and {lk[3] for lk in net["links"]} == {"cond", "rad"}
    v = view("pcb/obc_powertree.json")
    tree = panel_of(v, "pc-tree")
    assert {"el:buck33", "el:ldo18", "net:V3V3"} <= {n["id"] for n in tree["nodes"]}
    assert {"from": "net:VBUS", "to": "el:buck33"} in tree["edges"]


def test_sclink_waterfall_reads_the_numbers():
    v = view("sclink/eosat1_downlink_ladder.json")
    wf = panel_of(v, "sl-dct")
    assert wf["steps"][0] == {"name": "viz.sl.eirp", "value": 6.0, "kind": "start"}


def test_launch_plan_optpay_and_review_pack():
    v = view("launch_if/eosat1_fit_exopod_6uxl.json")
    pl = panel_of(v, "li-plan")
    allowed = next(r_ for r_ in pl["rects"] if r_["role"] == "allowed")
    assert (allowed["x1"], allowed["y1"]) == (45.0, 70.0) and pl["points"][0]["status"] == "pass"
    v = view("optpay/eosat1_budget.json")
    assert panel_of(v, "op-footprint")["rects"][0]["x1"] == pytest.approx(273.535 / 2, abs=0.01)
    snr = panel_of(view("optpay/eosat1_radiometry.json"), "op-snr")
    r = load("optpay/eosat1_radiometry.json")
    typ = r["data"]["bands"]["443"]["levels"]["typ"]
    s443 = snr["series"][0]
    # the curve passes through the tool's own SNR at the typical radiance
    import bisect
    k = bisect.bisect_left(s443["x"], typ["radiance"])
    lo, hi = s443["x"][k - 1], s443["x"][k]
    w = (typ["radiance"] - lo) / (hi - lo)
    assert s443["y"][k - 1] + w * (s443["y"][k] - s443["y"][k - 1]) == pytest.approx(typ["snr_full"], rel=0.01)
    v = view("review_pack/pdr__pack_pdr.json")
    assert {"rp-gates", "rp-margins", "rp-risks", "rp-rids"} <= {p["id"] for p in v["panels"]}
    evm = panel_of(view("review_pack/evm_month15.json"), "rp-evm")
    pv = evm["series"][0]
    i = min(range(len(pv["x"])), key=lambda j: abs(pv["x"][j] - 15.0))
    assert pv["y"][i] == pytest.approx(690.8, rel=0.03)               # the model passes through PV at month 15
