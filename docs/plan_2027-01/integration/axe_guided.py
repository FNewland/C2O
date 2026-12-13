"""axe-core on the guided SpaceCDF: six states, EN and FR, light and dark (integration pass).

    npm install --prefix /tmp/axe axe-core@4
    AXE_JS=/tmp/axe/node_modules/axe-core/axe.min.js python3 axe_guided.py /tmp/axe_out 1366   # or 1024
Needs SpaceCDF running (server SPACECDF_GUIDED=1 on :8000, front end on :5173) and Playwright.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "design" / "tests" / "e2e"))
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from walk_guided import Walk
import os
AXE = Path(os.environ["AXE_JS"]).read_text()
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1366
base = "http://localhost:5173"
results = {}

def axe(pg, name):
    pg.add_script_tag(content=AXE)
    r = pg.evaluate("""async () => { const r = await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}, resultTypes: ['violations']});
        return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.slice(0, 6).map(n => ({target: n.target.join(' '), summary: (n.failureSummary||'').slice(0, 300), html: n.html.slice(0, 200)})), count: v.nodes.length})) }""")
    results[name] = r
    print(name, [(v["id"], v["count"]) for v in r], flush=True)

def theme(pg, dark):
    cur = pg.evaluate("document.documentElement.dataset.theme || document.documentElement.className")
    isdark = "dark" in str(cur)
    if dark != isdark:
        pg.locator(".c2o-theme-toggle").first.click(); pg.wait_for_timeout(300)

def all4(w, pg, name):
    for lang in ("en", "fr"):
        w.lang(lang)
        for dark in (False, True):
            theme(pg, dark); pg.wait_for_timeout(250)
            axe(pg, f"{name}|{lang}|{'dark' if dark else 'light'}")
            pg.screenshot(path=str(OUT / f"{name}_{lang}_{'dark' if dark else 'light'}_{W}.png"))
    theme(pg, False); w.lang("en")

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": W, "height": 768})
    pg = ctx.new_page(); pg.set_default_timeout(12000); w = Walk(pg, OUT, base)
    pg.goto(base); pg.fill("input.c2o-input", "Ana Testperson"); pg.click("button[type=submit]")
    pg.get_by_role("button", name="Create New Mission").click()
    pg.fill("input >> nth=0", "Accessibility check")
    pg.fill("textarea >> nth=0", "Fire agencies in the north learn of new fires hours late; nothing affordable observes above 48N every day.")
    pg.fill("textarea >> nth=1", "Fire season May to October; duty officers read the detections each morning.")
    pg.click("text=Next →")
    pg.fill('[aria-label="Stakeholder 1: name / organisation"]', "Fire agency")
    pg.fill('[aria-label="Stakeholder 1: key need"]', "Detections each morning")
    pg.fill('[aria-label="Objective 1"]', "Detect fires larger than 1 ha above 48N")
    pg.fill('[aria-label="Objective 1: how to measure"]', "90 % of fires of 1 ha or more detected within 6 h")
    pg.click("text=+ Add objective")
    pg.fill('[aria-label="Objective 2"]', "Map the ice edge each week")
    pg.fill('[aria-label="Objective 2: how to measure"]', "edge position within 500 m")
    pg.click("text=Next →")
    pg.locator("button.c2o-choice-card", has_text="New dedicated CubeSat").first.click()
    pg.locator("textarea").first.fill("Existing sensors pass too rarely in the afternoon; a dedicated spacecraft gives control of the overpass time.")
    pg.click("text=Next →")
    pg.locator("button", has_text="Single Spacecraft").first.click()
    pg.wait_for_timeout(500)
    all4(w, pg, "6_create_mission")
    pg.get_by_role("button", name="Create Mission & Start Design").click()
    pg.wait_for_selector("[data-testid=guide-rail]", timeout=20000); pg.wait_for_timeout(1500)
    if pg.locator("button[aria-label=Close]").count(): pg.locator("button[aria-label=Close]").first.click()
    # roles screen
    pg.get_by_role("button", name="Seats", exact=True).first.click(); pg.wait_for_timeout(800)
    all4(w, pg, "5_roles_screen")
    pg.locator("button[aria-label=Close]").first.click(); pg.wait_for_timeout(300)
    w.claim("Customer"); w.week(2)
    if pg.locator("[data-testid=logbook-collapse]").count():
        pg.click("[data-testid=logbook-collapse]"); pg.wait_for_timeout(300)
    all4(w, pg, "1_customer_week2_task")
    if pg.locator("[data-testid=logbook-strip]").count(): pg.click("[data-testid=logbook-strip]"); pg.wait_for_timeout(400)
    all4(w, pg, "4_logbook_open")
    w.claim("Team leader"); w.claim("Mission analysis & ops"); w.role("Team leader")
    pg.locator(".c2o-appbar__levels [role=tab]").first.click()
    pg.check("[data-testid=show-everything]"); pg.click("#act-tab-analyses")
    pg.locator(".c2o-an__name", has_text="Design loop").click(); pg.wait_for_timeout(600)
    expect(pg.locator("[data-testid=run-design_loop]")).to_contain_text("Inputs needed")
    all4(w, pg, "2_analysis_gate_closed")
    pg.uncheck("[data-testid=show-everything]")
    w.role("Mission analysis & ops"); w.pick("Trade the operational orbit")
    pg.click("[data-testid=guide-open]"); pg.wait_for_timeout(800)
    pg.get_by_role("button", name="Evaluate Orbit Options").click()
    pg.wait_for_selector("[data-testid=pick-k0]", timeout=20000)
    for k in ("k0", "k3", "k6"): pg.check(f"[data-testid=pick-{k}]")
    pg.locator("[data-testid=trade-pick-orbit]").scroll_into_view_if_needed()
    all4(w, pg, "3_orbit_trade")
    b.close()
(OUT / f"axe_{W}.json").write_text(json.dumps(results, indent=1))
