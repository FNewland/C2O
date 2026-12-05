"""Screenshots of tool pages with an EOSAT-1 example run: light and dark, desktop and 375 px.

    python tools/c2o_web/scripts/screenshot_tools.py --url http://127.0.0.1:8111 \
        --out docs/plan_2026-12/tools_graphic powerbal:eosat1_balance.yaml thermnet:eosat1_we63_nominal.yaml

Each argument is <tool>:<example>. The example is run once (local sign-in: the browser's cookie
is the workspace), then the page is opened in four views and the result shown. Needs Playwright
with Chromium. Files: <tool>_<example stem>_<light|dark>_<desktop|375>.png (the result section; --full for the page).
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWS = [("light", "desktop", 1360), ("dark", "desktop", 1360), ("light", "375", 375), ("dark", "375", 375)]


def run_example(page, url, tool, ex, timeout_s=180):
    page.goto(f"{url}/{tool}")
    page.wait_for_selector("#runs")
    page.click(f'button[data-act="run-example"][data-name="{ex}"]')
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        page.wait_for_timeout(1500)
        if page.query_selector("#result h3"):
            return True
    return False


def show_latest(page, url, tool, ex, lang):
    page.goto(f"{url}/{tool}?lang={lang}")
    page.wait_for_selector("#runs button[data-run]", timeout=20000)
    rows = page.query_selector_all("#runs tbody tr")
    for row in rows:
        if ex in (row.inner_text() or ""):
            b = row.query_selector("button[data-run]")
            if b:
                b.click()
                break
    page.wait_for_selector("#result h3", timeout=20000)
    page.wait_for_timeout(900)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8111")
    ap.add_argument("--out", default="docs/plan_2026-12/tools_graphic")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--views", default="all", help="all or a comma list like light-desktop,dark-375")
    ap.add_argument("--full", action="store_true", help="whole page instead of the result section")
    ap.add_argument("cases", nargs="+")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    want = None if a.views == "all" else set(a.views.split(","))
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1360, "height": 900})
        page = ctx.new_page()
        for spec in a.cases:
            tool, ex = spec.split(":", 1)
            ok = run_example(page, a.url, tool, ex)
            print(spec, "ran" if ok else "TIMEOUT")
        state = ctx.storage_state()
        ctx.close()
        for theme, size, width in VIEWS:
            if want and f"{theme}-{size}" not in want:
                continue
            c = b.new_context(viewport={"width": width, "height": 900}, color_scheme=theme, storage_state=state,
                              device_scale_factor=1 if size == "desktop" else 2)
            pg = c.new_page()
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            for spec in a.cases:
                tool, ex = spec.split(":", 1)
                show_latest(pg, a.url, tool, ex, a.lang)
                stem = ex.rsplit("/", 1)[-1].rsplit(".", 1)[0]
                suffix = "" if a.lang == "en" else f"_{a.lang}"
                f = out / f"{tool}_{stem}_{theme}_{size}{suffix}.png"
                pg.mouse.move(1, 1)
                if a.full:
                    pg.screenshot(path=str(f), full_page=True)
                else:                       # the result's heading, verdicts and pictures
                    box = pg.evaluate("""() => {
                        const r = document.querySelector('#result').getBoundingClientRect();
                        const v = document.querySelector('#result .viz-result');
                        const b = v ? v.getBoundingClientRect().bottom : Math.min(r.bottom, r.top + 3000);
                        return {x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: b - r.top + 8}; }""")
                    pg.screenshot(path=str(f), full_page=True,
                                  clip={"x": box["x"], "y": box["y"], "width": box["w"], "height": box["h"]})
                print(f, "errors:" if errors else "", errors[:3])
            c.close()
        b.close()


if __name__ == "__main__":
    main()
