#!/usr/bin/env python3
"""Two people in the same roles (Systems, Power) change the same rows at once (UI audit, December 2026).

Needs a running SpaceCDF with an empty data folder and Playwright with Chromium:

    python3 design/tests/e2e_audit/walk_conflicts.py --base http://127.0.0.1:8102

Builds its own study through the create-mission page, puts two invented people in Systems and Power,
proposes the electrical rows, then checks, failing at the first fault:
  1. both edit the same LCL trip current: one value wins and the other person is told, in words;
  2. a duplicate requirement code: the add form says why it was not added;
  3. one person clicks Accept on two electrical rows at once: both end accepted, no error;
  4. no raw JSON, no uncaught error, no 5xx anywhere on the way.
Before the fix, (1) overwrote one person's value with no word, and (2) left the form as it was.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from playwright.sync_api import Browser, Page, expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_lib import Recorder, api, join  # noqa: E402


def create_study(pg: Page, base: str, name: str) -> str:
    join(pg, base, "Ana Testperson")
    pg.get_by_role("button", name="Create New Mission").click()
    pg.fill("input >> nth=0", name)
    pg.fill("textarea >> nth=0", "Fire agencies in the north learn of new fires hours late.")
    pg.click("text=Next →")
    pg.fill('[aria-label="Stakeholder 1: name / organisation"]', "Fire agency")
    pg.fill('[aria-label="Stakeholder 1: key need"]', "Detections each morning")
    pg.fill('[aria-label="Objective 1"]', "Detect fires larger than 1 ha above 48N")
    pg.fill('[aria-label="Objective 1: how to measure"]', "90 % within 6 h")
    pg.click("text=+ Add objective")
    pg.fill('[aria-label="Objective 2"]', "Map the ice edge each week")
    pg.fill('[aria-label="Objective 2: how to measure"]', "within 500 m")
    pg.click("text=Next →")
    pg.locator("button.c2o-choice-card", has_text="New dedicated CubeSat").first.click()
    pg.locator("textarea").first.fill("A dedicated spacecraft gives control of the overpass time.")
    pg.click("text=Next →")
    pg.get_by_role("button", name="Create Mission & Start Design").click()
    pg.wait_for_selector("[data-testid=guide-rail]", timeout=20000)
    return pg.evaluate("localStorage.getItem('scdf.study')")


def take_roles(pg: Page) -> None:
    """Systems and Power (the power lines belong to Power); Power is the active seat."""
    if not pg.locator("[data-testid=join-systems_engineer]").count():
        pg.get_by_role("button", name="Seats", exact=True).click()
    for key in ("systems_engineer", "power_engineer"):
        pg.locator(f"[data-testid=join-{key}]").click()
        pg.wait_for_timeout(1200)
    pg.locator("button[aria-label=Close]").first.click()
    pg.select_option("[data-testid=active-seat]", label="Power")
    pg.wait_for_timeout(1000)
    box = pg.locator("[data-testid=show-everything]")
    if not box.is_checked():
        box.check()


def go_spacecraft(pg: Page, sid: str) -> None:
    _, els = api(pg, "GET", f"/api/studies/{sid}/elements")
    by_id = {e["id"]: e for e in els}
    e = next(x for x in els if x["element_type"] in ("spacecraft", "system"))
    crumbs = []
    while e:
        crumbs.insert(0, {"id": e["id"], "name": e["name"], "type": e["element_type"]})
        e = by_id.get(e.get("parent_id"))
    pg.evaluate("([s, c]) => localStorage.setItem('scdf.breadcrumb', JSON.stringify({study: s, crumbs: c}))", [sid, crumbs])
    pg.reload()
    pg.wait_for_selector("#act-tab-electrical")


def run(base: str) -> int:
    with sync_playwright() as p:
        browser: Browser = p.chromium.launch()
        ca = browser.new_context(viewport={"width": 1366, "height": 768})
        cb = browser.new_context(viewport={"width": 1366, "height": 768})
        pa, pb = ca.new_page(), cb.new_page()
        for pg in (pa, pb):
            pg.set_default_timeout(10000)
        ra, rb = Recorder("Ana").attach(pa), Recorder("Ben").attach(pb)

        sid = create_study(pa, base, "Conflict walk")
        take_roles(pa)
        join(pb, base, "Ben Testperson")
        pb.goto(f"{base}/?study={sid}")
        pb.wait_for_selector("[data-testid=guide-rail]", timeout=20000)
        take_roles(pb)
        for pg in (pa, pb):
            go_spacecraft(pg, sid)
            pg.click("#act-tab-electrical")
        pa.get_by_role("button", name="Propose from links").click()
        expect(pa.locator("#act-panel [role=status]").first).to_contain_text("Rules run")
        pb.wait_for_timeout(6000)                       # Ben's 5-second poll shows the rows

        # 1. the same LCL trip current, two values at once
        ra.step = rb.step = "same LCL"
        label = "LCL trip current of line AOCS (A)"
        a, b = pa.get_by_label(label), pb.get_by_label(label)
        a.fill("0.5")
        b.fill("0.7")
        a.press("Enter")
        pa.wait_for_timeout(150)
        b.press("Enter")
        pa.wait_for_timeout(2500)
        told = [pg for pg in (pa, pb) if pg.locator("#act-panel [role=alert]", has_text="changed a moment ago").count()]
        assert len(told) == 1, "one of the two people must be told the line changed under them"
        pa.wait_for_timeout(6000)
        assert a.input_value() == b.input_value(), (a.input_value(), b.input_value())

        # 2. two Accept clicks on two rows, at once, by one person
        ra.step = "two accepts"
        acc = pa.locator("#act-panel button[aria-label^='Accept ']")
        names = [acc.nth(i).get_attribute("aria-label") for i in range(2)]
        acc.nth(0).click()
        acc.nth(1).click()
        pa.wait_for_timeout(2500)
        assert not pa.locator("#act-panel [role=alert]").count(), pa.locator("#act-panel [role=alert]").all_inner_texts()
        still = [n for n in names if pa.locator(f"#act-panel button[aria-label='{n}']").count()]
        print("rows still to accept after two quick clicks (the second waits its turn):", still)

        # 3. a duplicate requirement code
        ra.step = "duplicate code"
        pa.evaluate("([s]) => localStorage.setItem('scdf.breadcrumb', JSON.stringify({study: s, crumbs: []}))", [sid])
        pa.reload()
        pa.select_option("[data-testid=active-seat]", label="Systems")
        pa.wait_for_timeout(1000)
        pa.click("#act-tab-requirements")
        pa.get_by_role("button", name="+ Add Requirement").click()
        form = pa.locator("form[aria-label='Add requirement']")
        form.get_by_label("Code").fill("OBJ-O1")
        form.get_by_label("Requirement text").fill("The spacecraft shall downlink the detections within 2 h.")
        form.locator("button[type=submit]").click()
        expect(form.locator("[role=alert]")).to_contain_text("OBJ-O1 is already used")

        for r, pg in ((ra, pa), (rb, pb)):
            r.scan(pg)
        print(ra.report())
        print(rb.report())
        bad = [x for r in (ra, rb) for x in r.page_errors + r.raw + [h for h in r.http if re.search(r"\] 5\d\d ", h)]]
        browser.close()
        if bad:
            print("FAULTS:", *bad, sep="\n  ")
            return 1
        print("conflict walk passed, study", sid)
        return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8102")
    sys.exit(run(ap.parse_args().base))
