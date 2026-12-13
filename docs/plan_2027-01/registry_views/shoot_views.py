"""Screenshots and axe-core on the admin, instructor and student views of the welcome page.

    npm install --prefix /tmp/axe axe-core@4
    # the welcome page on :8090 with an invented registry (never a real class list):
    cd sim && SMO_REGISTRY_DIR=/tmp/c2oview/registry SMO_INSTRUCTORS=instructor.demo@c2o.live \\
        SMO_REGISTRY_NOW=2027-03-22T21:40:00Z python tools/portal.py --port 8090
    AXE_JS=/tmp/axe/node_modules/axe-core/axe.min.js python3 shoot_views.py OUT_DIR [TAG]

Every account is invented (shared/registry_fixture.json). Each page is opened at 1366 and 1024 px
in English and French; the script writes OUT_DIR/<page>_<lang>_<width>.png and axe.json, and
tabs through each page once to check that focus is visible on every stop.
"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

AXE = Path(os.environ["AXE_JS"]).read_text()
OUT = Path(sys.argv[1])
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
OUT.mkdir(parents=True, exist_ok=True)
BASE = os.environ.get("BASE", "http://127.0.0.1:8090")
OWNER, TA, STUDENT = "instructor.demo@c2o.live", "ta.demo@c2o.live", "ngozi.okafor@c2o.live"

PAGES = [  # (name, account, path, action after load)
    ("admin_today", OWNER, "/admin/today", None),
    ("admin_classes", OWNER, "/admin/classes", None),
    ("admin_timetable", OWNER, "/admin/timetable?week=2027-03-22", None),
    ("admin_slot_dialog", OWNER, "/admin/timetable?week=2027-03-22", "slot"),
    ("admin_missions", OWNER, "/admin/missions", None),
    ("admin_platform", OWNER, "/admin/platform", None),
    ("teach", TA, "/teach", None),
    ("class", STUDENT, "/class", None),
    ("welcome", STUDENT, "/", None),
]
if TAG:
    PAGES = [p for p in PAGES if p[0] in ("class", "welcome", "teach")]
RULES = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
results = {}


def axe(pg, name):
    pg.add_script_tag(content=AXE)
    r = pg.evaluate("""async (tags) => { const r = await axe.run(document, {runOnly: {type: 'tag', values: tags}, resultTypes: ['violations']});
        return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, count: v.nodes.length,
            nodes: v.nodes.slice(0, 5).map(n => ({target: n.target.join(' '), summary: (n.failureSummary || '').slice(0, 300), html: n.html.slice(0, 200)}))})) }""", RULES)
    results[name] = r
    print(name, [(v["id"], v["count"]) for v in r], flush=True)


def focus_walk(pg, name, stops=40):
    """Tab through the page: every focused element must show an outline or a box shadow."""
    bad = []
    pg.keyboard.press("Tab")
    for _ in range(stops):
        info = pg.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
            const s = getComputedStyle(e); return {tag: e.tagName, text: (e.innerText || e.value || e.getAttribute('aria-label') || '').slice(0, 40),
              outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0, shadow: s.boxShadow !== 'none'} }""")
        if info is None:
            break
        if not (info["outline"] or info["shadow"]):
            bad.append(info)
        pg.keyboard.press("Tab")
    results[name + "|focus"] = bad
    if bad:
        print(name, "focus not visible on", bad[:3], flush=True)


with sync_playwright() as p:
    b = p.chromium.launch()
    for width in (1366, 1024):
        for name, acct, path, act in PAGES:
            for lang in ("en", "fr"):
                ctx = b.new_context(viewport={"width": width, "height": 900},
                                    extra_http_headers={"X-Goog-Authenticated-User-Email": f"accounts.google.com:{acct}"})
                pg = ctx.new_page()
                pg.set_default_timeout(10000)
                url = BASE + path + (("&" if "?" in path else "?") + "lang=fr" if lang == "fr" else "")
                pg.goto(url)
                pg.wait_for_load_state("networkidle")
                pg.wait_for_timeout(600)
                if act == "slot":
                    pg.locator("[data-slot='w10-class']").first.click()
                    pg.wait_for_timeout(300)
                key = f"{name}_{lang}_{width}{TAG}"
                axe(pg, key)
                pg.screenshot(path=str(OUT / f"{key}.png"), full_page=act is None and name != "welcome")
                if lang == "en" and width == 1366 and act is None:
                    focus_walk(pg, key)
                ctx.close()
    b.close()
(OUT / f"axe{TAG}.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
print("violations:", sum(len(v) for k, v in results.items() if not k.endswith("|focus")),
      "focus problems:", sum(len(v) for k, v in results.items() if k.endswith("|focus")))
