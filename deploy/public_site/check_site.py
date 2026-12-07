#!/usr/bin/env python3
"""check_site.py: accessibility run and screenshots of a built public site, in a real browser.

Serves the tree with serve.py (the bucket's behaviour and response headers, Content-Security-Policy
included), opens it in Chromium through Playwright, and for each page and theme:

  * runs axe-core (WCAG 2.0/2.1/2.2 A and AA rules) and records every violation;
  * records console errors, page errors, CSP violations and failed or non-200 requests;
  * checks that nothing is wider than the window at 375 px (no sideways scrolling);
  * takes screenshots (desktop 1280 px and phone 375 px, EN and FR) into --shots.

Nothing is bundled: install once on the machine that runs it

    pip install playwright && python -m playwright install chromium
    npm install --prefix ~/.cache/c2o-axe axe-core        # or set AXE_JS=/path/to/axe.min.js

    python3 deploy/public_site/check_site.py --out deploy/public_site/out
           [--shots docs/plan_2026-12/public_site] [--no-shots]

Exit status 1 when axe reports a violation or a page logs an error.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import serve  # noqa: E402

TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def find_axe() -> Path:
    cands = [os.environ.get("AXE_JS", ""), str(Path.home() / ".cache/c2o-axe/node_modules/axe-core/axe.min.js"),
             "/tmp/axe/node_modules/axe-core/axe.min.js"]
    for c in cands:
        if c and Path(c).is_file():
            return Path(c)
    raise SystemExit("axe-core not found: npm install --prefix ~/.cache/c2o-axe axe-core (or set AXE_JS)")


def pages(out: Path) -> dict[str, str]:
    """name -> path: home, a tool page, the mission page and a step page with charts."""
    step = "example/thermnet-cases/"
    if not (out / step / "index.html").is_file():
        cands = sorted(p.parent.relative_to(out).as_posix() + "/" for p in (out / "example").glob("*/index.html")
                       if "data-viz-run" in p.read_text(encoding="utf-8"))
        step = cands[0] if cands else step
    return {"home": "", "tool": "tools/thermnet/", "mission": "example/", "step": step,
            "docs": "docs/", "books": "books/", "access": "access/"}


def run(out: Path, shots: Path | None, axe_js: Path) -> dict:
    from playwright.sync_api import sync_playwright
    srv, _ = serve.serve(out, 0)
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    axe_src = axe_js.read_text(encoding="utf-8")
    report = {"axe_version": None, "results": [], "errors": [], "overflow": []}
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for theme in ("light", "dark"):
                for lang in ("en", "fr"):
                    for width, label in ((1280, "desktop"), (375, "375")):
                        ctx = br.new_context(viewport={"width": width, "height": 900},
                                             color_scheme="light" if theme == "light" else "dark",
                                             device_scale_factor=1)
                        ctx.add_init_script(f"try{{localStorage.setItem('c2o.theme','{theme}')}}catch(e){{}}")
                        for name, path in pages(out).items():
                            url = base + ("fr/" if lang == "fr" else "") + path
                            page = ctx.new_page()
                            errs: list[str] = []
                            page.on("console", lambda m, errs=errs: errs.append(f"console {m.type}: {m.text}")
                                    if m.type in ("error", "warning") else None)
                            page.on("pageerror", lambda exc, errs=errs: errs.append(f"pageerror: {exc}"))
                            page.on("response", lambda r, errs=errs: errs.append(f"HTTP {r.status} {r.url}")
                                    if r.status >= 400 else None)
                            page.on("requestfailed", lambda r, errs=errs: errs.append(f"failed {r.url}"))
                            page.goto(url, wait_until="networkidle")
                            if page.locator("[data-viz-run]").count():
                                page.wait_for_selector(".viz-result", timeout=15000)
                            got_theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
                            if got_theme != theme:
                                errs.append(f"theme {got_theme!r} instead of {theme!r}")
                            if width == 375:
                                over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                                if over > 1:
                                    report["overflow"].append({"page": name, "lang": lang, "theme": theme, "px": over})
                            # axe: once per page, theme and language, at desktop width and at 375 px
                            page.evaluate(axe_src)
                            res = page.evaluate("""async (tags) => {
                                const r = await axe.run(document, {runOnly: {type: 'tag', values: tags},
                                                                   resultTypes: ['violations']});
                                return {version: axe.version, violations: r.violations.map(v => ({id: v.id,
                                  impact: v.impact, help: v.help, nodes: v.nodes.slice(0, 5).map(n => n.target.join(' '))}))};
                            }""", TAGS)
                            report["axe_version"] = res["version"]
                            report["results"].append({"page": name, "lang": lang, "theme": theme, "width": width,
                                                      "violations": res["violations"]})
                            if errs:
                                report["errors"].append({"page": name, "lang": lang, "theme": theme,
                                                         "width": width, "errors": errs})
                            if shots is not None and theme == "light" and name in ("home", "tool", "mission", "step"):
                                shots.mkdir(parents=True, exist_ok=True)
                                h = page.evaluate("document.documentElement.scrollHeight")
                                page.screenshot(path=str(shots / f"{name}_{lang}_{label}.png"), full_page=True,
                                                clip={"x": 0, "y": 0, "width": width, "height": min(h, 5200)})
                            if shots is not None and theme == "dark" and lang == "en" and label == "desktop" \
                                    and name in ("home", "step"):
                                h = page.evaluate("document.documentElement.scrollHeight")
                                page.screenshot(path=str(shots / f"{name}_{lang}_{label}_dark.png"), full_page=True,
                                                clip={"x": 0, "y": 0, "width": width, "height": min(h, 3600)})
                            page.close()
                        ctx.close()
            br.close()
    finally:
        srv.shutdown()
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="axe-core and screenshots for the public site")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--shots", type=Path, default=REPO / "docs" / "plan_2026-12" / "public_site")
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--json", type=Path, default=None, help="write the full report here")
    a = ap.parse_args()
    if not (a.out / "index.html").is_file():
        raise SystemExit(f"{a.out}: no built site (python3 deploy/public_site/build.py first)")
    rep = run(a.out, None if a.no_shots else a.shots, find_axe())
    if a.json:
        a.json.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    nviol = sum(len(r["violations"]) for r in rep["results"])
    print(f"axe-core {rep['axe_version']}: {len(rep['results'])} page runs, {nviol} violations")
    for r in rep["results"]:
        for v in r["violations"]:
            print(f"  {r['page']} {r['lang']} {r['theme']} {r['width']}: {v['id']} ({v['impact']}) {v['nodes'][:3]}")
    for x in rep["errors"]:
        print(f"  errors on {x['page']} {x['lang']} {x['theme']} {x['width']}: {x['errors'][:4]}")
    for x in rep["overflow"]:
        print(f"  wider than 375 px: {x}")
    return 1 if (nviol or rep["errors"] or rep["overflow"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
