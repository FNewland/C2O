#!/usr/bin/env python3
"""Open every activity tab of a study at mission, segment, system and subsystem level (UI audit).

    python3 design/tests/e2e_audit/walk_panels.py --base http://127.0.0.1:8102 --study <id> --lang fr --width 1024

Opens the study in a fresh browser (no seat: read-only), ticks "Show everything", then for each level
opens every tab, waits, and records console errors, failed or 4xx/5xx requests, uncaught errors, raw
JSON in the visible text, a pane that scrolls sideways, and (in French) text that reads as English.
Screenshots go to --out. Exit 1 when an uncaught error, a 5xx or raw JSON was seen.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_lib import Recorder, api, join, lang  # noqa: E402

EN = re.compile(r"\b(the|of|and|to|is|with|for|this|yet|from|your|are|not|will|each|before|after|first|which)\b", re.I)
FR = re.compile(r"\b(le|la|les|des|du|une|un|et|est|pour|avec|dans|sur|pas|vos|votre|aux|au)\b", re.I)
TEXTS = """() => { const out = []; const w = document.createTreeWalker(document.querySelector('#act-panel') || document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const s = n.textContent.trim(); const p = n.parentElement; if (!s || s.length < 12) continue;
  if (p.closest('textarea,input,code,.mono')) continue; out.push(s.slice(0, 160)) } return out }"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8102")
    ap.add_argument("--study", required=True)
    ap.add_argument("--lang", default="en", choices=["en", "fr"])
    ap.add_argument("--width", type=int, default=1366)
    ap.add_argument("--out", default="/tmp/spacecdf_walk_panels")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    english: dict[str, str] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_context(viewport={"width": a.width, "height": 768}).new_page()
        r = Recorder(f"{a.study} {a.lang} {a.width}").attach(pg)
        join(pg, a.base, "Walk Testperson")
        pg.evaluate("s => localStorage.setItem('scdf.study', s)", a.study)
        _, els = api(pg, "GET", f"/api/studies/{a.study}/elements")
        by_id = {e["id"]: e for e in els}

        def crumbs(kind: str | None) -> list[dict]:
            types = {"system": ("system", "spacecraft")}.get(kind or "", (kind,))
            e = next((x for x in els if x["element_type"] in types), None) if kind else None
            chain: list[dict] = []
            while e:
                chain.insert(0, {"id": e["id"], "name": e["name"], "type": e["element_type"]})
                e = by_id.get(e.get("parent_id"))
            return chain

        for level, kind in (("L0", None), ("L1", "segment"), ("L2", "system"), ("L3", "subsystem")):
            pg.evaluate("([s, c]) => localStorage.setItem('scdf.breadcrumb', JSON.stringify({study: s, crumbs: c}))",
                        [a.study, crumbs(kind)])
            pg.reload()
            pg.wait_for_timeout(2500)
            lang(pg, a.lang)
            box = pg.locator("[data-testid=show-everything]")
            if box.count() and not box.is_checked():
                box.check()
            tabs = pg.locator("[id^=act-tab-]")
            for tid in [tabs.nth(i).get_attribute("id") for i in range(tabs.count())]:
                r.step = f"{level}/{tid[8:]}"
                try:
                    pg.click(f"#{tid}", timeout=4000)
                except Exception:  # noqa: BLE001 - tab hidden at this level
                    continue
                pg.wait_for_timeout(1800)
                r.scan(pg)
                wide = pg.evaluate("() => { const p = document.querySelector('#act-panel'); return p ? p.scrollWidth - p.clientWidth : 0 }")
                if wide > 4:
                    print(f"  pane scrolls sideways by {wide} px: {r.step}")
                if a.lang == "fr":
                    for s in pg.evaluate(TEXTS):
                        if len(EN.findall(s)) >= 2 and not FR.search(s):
                            english.setdefault(s, r.step)
                pg.screenshot(path=str(out / f"{a.lang}_{a.width}_{level}_{tid[8:]}.png"))
        browser.close()
    for s, where in english.items():
        print(f"  English? [{where}] {s}")
    print(r.report())
    bad = r.page_errors + r.raw + [h for h in r.http if re.search(r"\] 5\d\d ", h)]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
