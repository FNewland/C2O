#!/usr/bin/env python3
"""WP6 browser walk-through (playwright, chromium) against a running SpaceCDF.

    SPACECDF_INSTRUCTORS=prof@c2o.live uvicorn spacecdf_server.app:app --port 8765   (with the built frontend)
    python tests/e2e_wp6/walkthrough.py --base http://127.0.0.1:8765 --shots /tmp/wp6/shots

1. The instructor walks the mission wizard to "Create mission & start design" (the three
   choices, EN and FR screenshots) with 6 roles in the room.
2. Adds 26 invented people to the roster and puts everyone in Customer with one press.
3. Puts two of them in Power + Thermal; both open the study in their own browser.
4. Bram edits the EPS mass; Ana's edit from the old version gets the conflict naming Bram; Ana
   writes a proposal in the Proposals tab; Bram (same role) sees it and comments.
5. Ana downloads her decision log as PDF (WP1 file name).
Identity is the IAP header, as behind Google IAP. Invented people only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import expect, sync_playwright

GIVEN = ["Ana", "Bram", "Chloe", "Dev", "Eitan", "Fatou", "Gus", "Hana", "Ines", "Jules", "Kofi", "Lea", "Milo",
         "Nadia", "Omar", "Priya", "Quinn", "Rosa", "Sami", "Tariq", "Uma", "Victor", "Wen", "Xavier", "Yara", "Zoe"]


def ctx(browser, email: str, name: str, lang: str = "en"):
    c = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True,
                            extra_http_headers={"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}"})
    c.add_init_script(f"localStorage.setItem('spacecdf-username', {json.dumps(name)}); localStorage.setItem('scdf.lang', '{lang}');")
    return c


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8765")
    ap.add_argument("--shots", default="/tmp/wp6/shots")
    a = ap.parse_args()
    shots = Path(a.shots)
    shots.mkdir(parents=True, exist_ok=True)
    base = a.base
    with sync_playwright() as p:
        b = p.chromium.launch()
        prof = ctx(b, "prof@c2o.live", "Prof Demo").new_page()
        prof.goto(base + "/")
        prof.get_by_role("button", name="Create New Mission").click()
        prof.get_by_placeholder("e.g., ArcticWatch-1").fill("Boreal Watch")
        prof.locator("textarea").first.fill("Wildfire crews in northern Ontario need a morning map of new hot spots.")
        prof.get_by_role("button", name="Next →").click()
        prof.get_by_placeholder("Name / organisation").fill("Ontario fire service")
        prof.get_by_role("textbox", name="Objective 1", exact=True).fill("map new hot spots every morning")
        prof.get_by_role("button", name="+ Add objective").click()
        prof.get_by_role("textbox", name="Objective 2", exact=True).fill("deliver the map within 3 hours")
        prof.get_by_role("button", name="Next →").click()
        prof.locator(".c2o-choice-card").first.wait_for(timeout=60_000)
        prof.locator(".c2o-choice-card").first.click()
        prof.get_by_label("Why this approach?").fill("A dedicated small satellite gives the morning pass the crews need.")
        prof.get_by_role("button", name="Next →").click()
        expect(prof.get_by_test_id("create-mission-choices")).to_be_visible(timeout=20_000)
        prof.get_by_label("Low Earth orbit (LEO), not sun-synchronous").check()
        prof.get_by_label("Release from the space station").check()
        prof.locator("[data-choice=orbit_type] details summary").click()
        prof.get_by_test_id("wizard-team-size").select_option("6")
        prof.screenshot(path=str(shots / "01_create_mission_en.png"), full_page=True)
        # French view of the same page (EN | FR toggle in the wizard bar)
        prof.get_by_role("button", name="FR", exact=True).click()
        expect(prof.get_by_text("Trois choix possibles dès maintenant")).to_be_visible(timeout=10_000)
        prof.screenshot(path=str(shots / "01_create_mission_fr.png"), full_page=True)
        prof.get_by_role("button", name="EN", exact=True).click()
        prof.get_by_role("button", name="Create Mission & Start Design").click()
        prof.wait_for_function("() => !!localStorage.getItem('scdf.study')", timeout=60_000)
        sid = prof.evaluate("localStorage.getItem('scdf.study')")
        print("study", sid)

        # 2. roster of 26 and everyone as Customer
        prof.goto(f"{base}/?study={sid}")
        prof.get_by_role("button", name="Seats").first.click()
        text = "\n".join(f"{g} Testperson, {g.lower()}.t@c2o.live" for g in GIVEN)
        prof.get_by_label("Add people (one per line: name, then an optional c2o.live address)").fill(text)
        prof.get_by_role("button", name="Add to the roster").click()
        expect(prof.get_by_text("26 people on the roster.")).to_be_visible(timeout=20_000)
        prof.get_by_test_id("everyone-customer").click()
        prof.get_by_role("button", name="Put everyone in").click()
        expect(prof.get_by_test_id("role-customer").get_by_text("26 people")).to_be_visible(timeout=20_000)
        # 3. two people in Power + Thermal (through the API of the same browser session)
        r = prof.request.post(f"{base}/api/studies/{sid}/team/roles/assign", data={
            "role": "power_engineer+thermal_engineer", "person_ids": ["iap:ana.t@c2o.live", "iap:bram.t@c2o.live"]})
        assert r.ok, r.text()
        prof.reload()
        prof.get_by_role("button", name="Seats").first.click()
        expect(prof.get_by_test_id("role-customer")).to_be_visible(timeout=20_000)
        prof.screenshot(path=str(shots / "02_roles_26_customers.png"), full_page=True)

        ana = ctx(b, "ana.t@c2o.live", "Ana Testperson").new_page()
        bram = ctx(b, "bram.t@c2o.live", "Bram Testperson").new_page()
        for pg in (ana, bram):
            pg.goto(f"{base}/?study={sid}")
            pg.get_by_test_id("active-seat").select_option("power_engineer")
        els = ana.request.get(f"{base}/api/studies/{sid}/elements").json()
        eps = next(e for e in els if (e.get("subsystem_domain") or "").lower() in ("power", "eps"))
        # 4. concurrent edits in one role
        r1 = bram.request.patch(f"{base}/api/elements/{eps['id']}", headers={"X-C2O-Seat": "power_engineer"},
                                data={"version": eps["version"], "mass_kg": 0.42})
        assert r1.ok, r1.text()
        r2 = ana.request.patch(f"{base}/api/elements/{eps['id']}", headers={"X-C2O-Seat": "power_engineer"},
                               data={"version": eps["version"], "mass_kg": 0.5})
        assert r2.status == 409 and r2.json()["detail"]["last_change"]["person_name"] == "Bram Testperson", r2.text()
        print("conflict names", r2.json()["detail"]["last_change"]["person_name"])
        # Ana proposes through the UI
        ana.get_by_role("button", name="Seats").first.click()
        ana.get_by_role("tab", name="Proposals").click()
        ana.get_by_test_id("write-proposal").click()
        ana.get_by_test_id("proposal-element").select_option(eps["id"])
        ana.get_by_test_id("proposal-value").fill("0.48")
        ana.get_by_test_id("proposal-title").fill("Heavier battery pack")
        ana.get_by_test_id("proposal-rationale").fill("The eclipse case needs a third cell; 0.06 kg more.")
        ana.get_by_label("Team leader + Systems").check()
        ana.get_by_test_id("proposal-send").click()
        expect(ana.get_by_text("Heavier battery pack")).to_be_visible(timeout=20_000)
        ana.screenshot(path=str(shots / "03_proposal_written.png"), full_page=True)
        bram.get_by_role("button", name="Seats").first.click()
        bram.get_by_role("tab", name="Proposals").click()
        expect(bram.get_by_text("Heavier battery pack")).to_be_visible(timeout=20_000)
        bram.get_by_placeholder("Add a comment").fill("Agreed, the CG stays inside the envelope.")
        bram.get_by_role("button", name="Comment", exact=True).click()
        expect(bram.get_by_text("Agreed, the CG stays inside the envelope.")).to_be_visible(timeout=20_000)
        bram.screenshot(path=str(shots / "04_proposal_comment_same_role.png"), full_page=True)
        # 5. Ana's decision log
        ana.get_by_role("tab", name="Decision log").click()
        ana.screenshot(path=str(shots / "05_decision_log.png"), full_page=True)
        with ana.expect_download() as dl:
            ana.get_by_test_id("dl-pdf").click()
        d = dl.value
        out = shots / d.suggested_filename
        d.save_as(str(out))
        print("decision log", d.suggested_filename, out.stat().st_size, "bytes")
        assert d.suggested_filename.startswith("ON27_W") and d.suggested_filename.endswith("_DL_Testperson_Ana.pdf")
        b.close()
    print("walk-through OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
