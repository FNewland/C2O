#!/usr/bin/env python3
"""Verification planning (winter 2027): walk the tool and take the screenshots.

    a requirement written, its row offering a starting suggestion, accepted, then a second entry
    written by hand (two verification entries on one requirement);
    the verification matrix with its gaps (all, then "only requirements with gaps");
    the test plan built from 24 entries (proposed groupings, model philosophy decided, a shared
    campaign agreed by its roles, order problems shown);
    the exported draft test plan (PDF pages rendered to PNG, both languages);
    the guided tasks of weeks 2, 4 and 5 (needs checked, coverage with verification, test plan).

Needs a running SpaceCDF (server and front end) and Playwright with Chromium:

    DATABASE_URL=sqlite+aiosqlite:////tmp/vv/walk.db SPACECDF_DATA_DIR=/tmp/vv/data \\
        uvicorn spacecdf_server.app:app --port 8000 --app-dir design &
    cd design/frontend && npx vite --port 5173 &
    python3 design/tests/e2e/walk_verification.py --base http://localhost:5173 --out docs/plan_2027-01/spacecdf_verification

Screenshots: <out>/<nn>_<step>_<lang>_<width>.png (EN and FR; 1366 and 1024 wide). axe-core is run on
the three new screens when ``--axe`` names a local axe.min.js; the result goes to <out>/axe.json.
Invented names only. Every step asserts what the student should see.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

NAME = "Bea Testperson"
HDR = {"Content-Type": "application/json", "X-C2O-Name": NAME.replace(" ", "%20"), "X-C2O-Client": "walk-verification"}

# Northern Fire and Ice, shortened: codes and wording after design/configs/examples/nfi
REQS = [
    ("SN-02", "stakeholder", None, None, "Communities need ice-on, ice-off and break-up information for the sites they select, openly published.", {"priority": 1}),
    ("SN-05", "stakeholder", None, None, "Regulators need licensable spectrum use and disposal within 5 years.", {"priority": 1}),
    ("MIS-DAT-04", "mission", "SN-02", "performance", "During break-up, Level-2 ice products for each community site shall be delivered within 48 h of acquisition.", {"acceptance": "<= 48 h"}),
    ("MIS-SCI-10", "mission", "SN-02", "performance", "The geolocation error of Level-2 products shall be at most 120 m (1 sigma) after registration to Landsat.", {"acceptance": "<= 120 m"}),
    ("REG-SPC-04", "mission", "SN-05", "regulatory", "An ISED earth station licence for each of the 4 ground stations shall be granted at least 12 months before launch.", {}),
    ("MIS-DIS-01", "mission", "SN-05", "regulatory", "The mission shall re-enter within 5 years of the end of operational life with a probability of at least 0.90.", {}),
    ("SEG-SS-02", "system", "MIS-SCI-10", "performance", "The space segment shall point the payload boresight to any target within 30 deg roll and settle within 60 s.", {}),
    ("SYS-STR-01", "system", "MIS-DAT-04", "performance", "The spacecraft shall survive the protoflight random vibration level, 3 axes.", {}),
    ("SYS-THM-01", "system", "MIS-DAT-04", "performance", "Every unit shall stay within its operating limits over the orbit, hot and cold cases.", {}),
    ("SYS-RF-01", "system", "REG-SPC-04", "regulatory", "The spacecraft shall transmit only on the assigned frequencies, bandwidths and powers.", {}),
    ("ADC-PNT-01", "subsystem", "SEG-SS-02", "performance", "The ADCS shall control the boresight to within 1.0 deg (3 sigma).", {"acceptance": "<= 1.0 deg 3 sigma"}),
    ("OBD-SW-01", "subsystem", "MIS-DAT-04", "functional", "The on-board software shall run a stored plan for 48 h without ground contact.", {}),
    ("EPS-BAT-01", "subsystem", "SYS-THM-01", "performance", "The battery shall stay between 0 and 40 degC in every mode.", {}),
    ("STR-ENV-01", "subsystem", "SYS-STR-01", "functional", "The structure shall fit the 3U deployer envelope.", {}),
]

# (code, method, level, stage, model, what, criterion, role, test kind)
ENTRIES = [
    ("SN-02", "T", "in_orbit", "in_orbit", "", "Communities confirm the products of their sites in the first break-up season", "3 sites confirm", "customer", None),
    ("MIS-DAT-04", "A", "segment", "development", "design files", "Data-flow analysis from acquisition to delivery", "<= 48 h", "mission_analyst", None),
    ("MIS-DAT-04", "T", "segment", "qualification", "EM", "End-to-end test through the ground station network", "products delivered in < 48 h", "comms_engineer", None),
    ("MIS-SCI-10", "A", "segment", "development", "design files", "Pointing and timing budget", "<= 120 m", "aocs_engineer", None),
    ("MIS-SCI-10", "T", "in_orbit", "in_orbit", "flight", "Register scenes to Landsat in commissioning", "<= 120 m on 5 scenes", "payload_lead", None),
    ("REG-SPC-04", "R", "segment", "development", "", "Review of the filing plan", "dates 12 months before launch", "comms_engineer", None),
    ("REG-SPC-04", "I", "segment", "acceptance", "", "Inspection of the four licences", "four licences granted", "team_leader", None),
    ("MIS-DIS-01", "A", "segment", "development", "design files", "Lifetime analysis at solar minimum with the drag sail", ">= 0.90 within 5 years", "propulsion_engineer", None),
    ("SEG-SS-02", "T", "spacecraft", "qualification", "EM", "Closed-loop slew on the flat-sat", "settled in < 60 s", "aocs_engineer", "integration_test"),
    ("SYS-STR-01", "T", "spacecraft", "qualification", "PFM", "Random vibration, 3 axes, protoflight level", "no shift > 5 % in the signature sweep", "structures_engineer", None),
    ("SYS-STR-01", "A", "spacecraft", "development", "design files", "Finite-element analysis of the first mode", ">= 100 Hz", "structures_engineer", None),
    ("SYS-THM-01", "A", "spacecraft", "development", "design files", "Thermal network, hot and cold cases", "every unit within limits, 10 K margin", "thermal_engineer", None),
    ("SYS-THM-01", "T", "spacecraft", "qualification", "PFM", "Thermal vacuum cycling, 4 cycles", "functional test passed at each plateau", "thermal_engineer", None),
    ("SYS-RF-01", "T", "spacecraft", "qualification", "PFM", "RF compatibility and emitted power test", "within the licence mask", "comms_engineer", None),
    ("ADC-PNT-01", "T", "unit", "acceptance", "PFM", "Star tracker acceptance test", "noise <= 10 arcsec", "aocs_engineer", None),
    ("OBD-SW-01", "T", "unit", "development", "EM", "Plan executor unit tests", "all pass", "comms_engineer", "unit_test"),
    ("OBD-SW-01", "T", "spacecraft", "qualification", "EM", "Stored plan for 48 h on the flat-sat", "no ground contact needed", "comms_engineer", "system_test"),
    ("EPS-BAT-01", "A", "subsystem", "development", "design files", "Battery thermal analysis", "0 to 40 degC", "power_engineer", None),
    ("EPS-BAT-01", "T", "spacecraft", "qualification", "PFM", "Thermal vacuum, battery temperatures logged", "0 to 40 degC", "power_engineer", None),
    ("STR-ENV-01", "I", "spacecraft", "acceptance", "PFM", "Fit check in the deployer and mass properties", "fits; mass <= 4 kg", "structures_engineer", None),
    ("STR-ENV-01", "T", "spacecraft", "qualification", "PFM", "Deployment of antennas and drag sail", "all deploy", "structures_engineer", None),
    ("SYS-STR-01", "T", "spacecraft", "qualification", "PFM", "Full functional test before and after each environmental test", "all functions pass", "systems_engineer", None),
]


def api(base_api: str, method: str, path: str, body=None):
    req = urllib.request.Request(base_api + path, method=method, headers=HDR, data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"null")


def seed(base_api: str) -> tuple[str, dict]:
    st = api(base_api, "POST", "/api/studies/", {"requirements": {"name": "Northern Fire and Ice (walk)"}})
    sid = st["id"]
    ids = {}
    for code, level, parent, rtype, text, extra in REQS:
        body = {"study_id": sid, "code": code, "level": level, "text": text, "status": "draft", **extra}
        if rtype:
            body["req_type"] = rtype
        if parent:
            body["parent_id"] = ids[parent]
        r = api(base_api, "POST", "/api/requirements/", body)
        ids[code] = r["id"]
    return sid, ids


def add_entries(base_api: str, ids: dict) -> int:
    n = 0
    for code, m, lv, stg, model, what, crit, role, kind in ENTRIES:
        api(base_api, "POST", f"/api/requirements/{ids[code]}/verification", {
            "method": m, "level": lv, "stage": stg, "item_model": model or None, "activity": what,
            "acceptance_criterion": crit, "role": role, "test_kind": kind, "facility": ""})
        n += 1
    return n


class Walk:
    def __init__(self, page: Page, out: Path):
        self.pg, self.out, self.n = page, out, 0
        self.errors: list[str] = []
        page.on("pageerror", lambda e: self.errors.append(str(e)[:300]))

    def lang(self, lang: str) -> None:
        btn = self.pg.locator(".c2o-lang__item", has_text=lang.upper()).first
        if btn.count():
            btn.dispatch_event("click")
            self.pg.wait_for_timeout(300)

    def shot(self, name: str, *, langs=("en", "fr"), widths=(1366, 1024), full=False, target=None) -> None:
        self.n += 1
        for lang in langs:
            self.lang(lang)
            for w in widths:
                self.pg.set_viewport_size({"width": w, "height": 800})
                self.pg.wait_for_timeout(450)
                path = str(self.out / f"{self.n:02d}_{name}_{lang}_{w}.png")
                if target is not None:
                    target.screenshot(path=path)
                else:
                    self.pg.screenshot(path=path, full_page=full)
        self.pg.set_viewport_size({"width": 1366, "height": 800})
        self.lang("en")

    def level(self, i: int) -> None:
        self.pg.locator(".c2o-appbar__levels [role=tab]").nth(i).click()
        self.pg.wait_for_timeout(700)

    def everything(self) -> None:
        box = self.pg.locator("[data-testid=show-everything]")
        if box.count() and not box.is_checked():
            box.check()
            self.pg.wait_for_timeout(400)

    def axe(self, axe_js: str | None, name: str, results: dict) -> None:
        if not axe_js:
            return
        self.pg.add_script_tag(path=axe_js)
        res = self.pg.evaluate("""async () => { const r = await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}});
            return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.map(n => n.target.join(' ')).slice(0, 8)})) }""")
        results[name] = res


def run(base: str, base_api: str, out: Path, axe_js: str | None) -> int:
    out.mkdir(parents=True, exist_ok=True)
    sid, ids = seed(base_api)
    axe_results: dict = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1366, "height": 800}, accept_downloads=True)
        pg = ctx.new_page()
        pg.set_default_timeout(10000)
        w = Walk(pg, out)
        pg.goto(base)
        pg.evaluate("([k, v]) => { localStorage.setItem(k, v); localStorage.setItem('c2o.req.view', 'level') }", ["scdf.study", sid])
        pg.goto(base)
        if pg.locator("input.c2o-input").count() and pg.locator("button[type=submit]").count():
            pg.fill("input.c2o-input", NAME)
            pg.click("button[type=submit]")
        pg.wait_for_timeout(2500)
        if pg.locator("button[aria-label=Close]").count():
            pg.locator("button[aria-label=Close]").first.click()
        w.everything()

        # ── 1. a requirement written, the suggestion accepted, a second entry by hand ───────────
        pg.click("#act-tab-requirements")
        pg.wait_for_timeout(800)
        pg.get_by_role("button", name="+ Add Requirement").click()
        form = pg.locator("form[aria-label='Add requirement']")
        expect(form).not_to_contain_text("Verification method")                 # no method chosen in advance
        form.locator("select").nth(1).select_option("system")
        form.locator("select").nth(2).select_option("performance")
        form.locator("input.c2o-reqs__codein").fill("SYS-PNT-02")
        form.locator(".c2o-reqs__textfield input").fill("The spacecraft shall point the payload boresight to within 1.0 deg (3 sigma) during imaging.")
        form.get_by_role("button", name="Add").click()
        ed = pg.locator("[data-testid=verification-editor]").first
        expect(ed).to_be_visible()
        expect(ed.locator("[data-testid=verification-offer]")).to_contain_text("Nothing is decided until you accept or change it")
        expect(ed).to_contain_text("no verification yet")
        ed.scroll_into_view_if_needed()
        w.shot("requirement_written_offer_waiting")
        ed.locator("[data-testid=verification-offer] button", has_text="Accept").first.click()
        pg.wait_for_timeout(900)
        expect(ed.locator("[data-testid=verification-entry]")).to_have_count(1)
        ed.get_by_role("button", name="Edit entry").click()
        f = ed.locator("[data-testid=verification-form]")
        f.get_by_label("What will be done (one sentence)").fill("Pointing budget from the ADCS simulation, worst case of the year")
        f.get_by_label("Success criterion").fill("<= 1.0 deg, 3 sigma")
        f.get_by_label("Responsible role").select_option("aocs_engineer")
        f.get_by_role("button", name="Save entry").click()
        pg.wait_for_timeout(800)
        ed.locator("[data-testid=verification-add]").click()
        f = ed.locator("[data-testid=verification-form]")
        f.get_by_label("Method").select_option("T")
        f.get_by_label("Level where it is done").select_option("in_orbit")
        f.get_by_label("Stage").select_option("in_orbit")
        f.get_by_label("Responsible role").select_option("mission_analyst")
        f.get_by_label("Model or item").fill("flight")
        f.get_by_label("What will be done (one sentence)").fill("Point at a star field in commissioning and compare with the catalogue")
        w.shot("second_entry_form", widths=(1366,))
        f.get_by_label("Success criterion").fill("<= 1.0 deg, 3 sigma, over 10 targets")
        f.get_by_label("Facilities or tools").fill("mission control, star catalogue")
        f.get_by_role("button", name="Save entry").click()
        pg.wait_for_timeout(1000)
        expect(ed.locator("[data-testid=verification-entry]")).to_have_count(2)
        expect(ed).to_contain_text("Analysis at spacecraft level, development")
        expect(ed).to_contain_text("Test in orbit, in-orbit commissioning")
        ed.scroll_into_view_if_needed()
        w.shot("requirement_two_entries")
        w.axe(axe_js, "requirements_editor", axe_results)
        # the SMART check now has the "verifiable: how?" line
        pg.get_by_role("button", name="SMART Check").click()
        pg.wait_for_timeout(1200)
        expect(pg.locator("body")).to_contain_text("verifiable: how?")
        w.shot("smart_check_verifiable_line", widths=(1366,))

        # ── 2. the matrix with gaps ──────────────────────────────────────────────────────────────
        n = add_entries(base_api, ids)
        assert n + 2 >= 20
        w.level(4)
        w.everything()
        tab = pg.get_by_role("tab", name="Verification matrix")
        tab.click()
        mx = pg.locator("[data-testid=verification-matrix]")
        expect(mx).to_be_visible()
        expect(mx).to_contain_text("Requirements with a gap that stops the PDR line")
        expect(mx.locator("[data-testid=matrix-row][data-code='SN-05']")).to_contain_text("no verification yet")
        w.shot("matrix_all")
        w.axe(axe_js, "verification_matrix", axe_results)
        mx.get_by_label("Only requirements with gaps").check()
        pg.wait_for_timeout(500)
        mx.locator("[data-testid=matrix-row][data-code='SN-05'] button").click()
        pg.wait_for_timeout(800)
        w.shot("matrix_gaps_only_row_open")
        mx.get_by_label("Only requirements with gaps").uncheck()
        mx.get_by_label("Method").select_option("T")
        mx.get_by_label("Stage").select_option("qualification")
        pg.wait_for_timeout(400)
        w.shot("matrix_filter_tests_qualification", widths=(1366,))

        # ── 3. the test plan from 24 entries ─────────────────────────────────────────────────────
        pg.get_by_role("tab", name="Test plan").click()
        tpb = pg.locator("[data-testid=test-plan-builder]")
        expect(tpb).to_be_visible()
        tpb.locator("[data-testid=tp-propose]").click()
        pg.wait_for_timeout(1800)
        cards = tpb.locator("[data-testid=tp-campaign]")
        assert cards.count() >= 8, cards.count()
        expect(tpb).to_contain_text("Vibration and shock")
        expect(tpb).to_contain_text("Thermal vacuum")
        expect(tpb).to_contain_text("In-orbit commissioning")
        w.shot("test_plan_proposed")
        # the model philosophy, as a team decision
        tpb.get_by_label("Protoflight").check()
        tpb.get_by_label("Why this philosophy (cost, risk, schedule, heritage)").fill(
            "One flight model fits the budget; the flat-sat engineering model carries the software and FDIR tests.")
        tpb.get_by_role("button", name="Record the decision").click()
        pg.wait_for_timeout(1200)
        expect(tpb.locator("[data-testid=tp-philosophy]")).to_contain_text("Decided by")
        # a shared campaign: thermal vacuum (thermal and power), agreed role by role
        tv = tpb.locator("[data-testid=tp-campaign]", has_text="Thermal vacuum").first
        tv.scroll_into_view_if_needed()
        tv.get_by_label("Role that agrees").select_option(index=1)
        tv.get_by_role("button", name="Agree", exact=True).click()
        pg.wait_for_timeout(1200)
        tv = tpb.locator("[data-testid=tp-campaign]", has_text="Thermal vacuum").first
        expect(tv.locator("[data-testid=tp-agreement]")).to_contain_text("not yet")
        tv.scroll_into_view_if_needed()
        w.shot("shared_campaign_half_agreed", target=tv)
        tv.get_by_label("Role that agrees").select_option(index=1)
        tv.get_by_role("button", name="Agree", exact=True).click()
        pg.wait_for_timeout(1200)
        tv = tpb.locator("[data-testid=tp-campaign]", has_text="Thermal vacuum").first
        expect(tv).to_contain_text("agreed by every role")
        # commissioning moved first: the tool shows the order problem, the team fixes it
        last = tpb.locator("[data-testid=tp-campaign]").last
        tpb.locator("[data-testid=tp-philosophy]").scroll_into_view_if_needed()
        w.shot("test_plan_after_decisions")
        w.axe(axe_js, "test_plan_builder", axe_results)

        # ── 4. the exported draft plan ───────────────────────────────────────────────────────────
        for lang in ("en", "fr"):
            data = urllib.request.urlopen(f"{base_api}/api/studies/{sid}/test-plan/draft?fmt=pdf&lang={lang}", timeout=60).read()
            pdf = out / f"draft_test_plan_{lang}.pdf"
            pdf.write_bytes(data)
            md = urllib.request.urlopen(f"{base_api}/api/studies/{sid}/test-plan/draft?fmt=md&lang={lang}", timeout=60).read().decode()
            (out / f"draft_test_plan_{lang}.md").write_text(md, encoding="utf-8")
            assert ("DRAFT FOR THE TEAM TO REVIEW" if lang == "en" else "ÉBAUCHE À REVOIR PAR L’ÉQUIPE") in md
            subprocess.run(["pdftoppm", "-png", "-r", "70", "-f", "1", "-l", "3", str(pdf), str(out / f"{w.n + 1:02d}_draft_pdf_{lang}")], check=False)
            mx_pdf = urllib.request.urlopen(f"{base_api}/api/studies/{sid}/verification/export?fmt=pdf&lang={lang}", timeout=60).read()
            (out / f"verification_matrix_{lang}.pdf").write_bytes(mx_pdf)
            subprocess.run(["pdftoppm", "-png", "-r", "60", "-f", "1", "-l", "1", str(out / f"verification_matrix_{lang}.pdf"),
                            str(out / f"{w.n + 2:02d}_matrix_pdf_{lang}")], check=False)
        w.n += 2

        # ── 5. the guided tasks ──────────────────────────────────────────────────────────────────
        def week(k: int) -> None:
            sel = pg.locator("[data-testid=guide-week]")
            if sel.count():
                sel.select_option(str(k))
                pg.wait_for_timeout(900)
        def pick(title: str) -> None:
            pg.locator(".c2o-outline__row", has_text=title).first.click()
            pg.wait_for_timeout(600)
        rail = pg.locator("[data-testid=guide-rail]")
        if rail.count():
            week(2)
            pick("Say how each need will be checked")
            expect(rail).to_contain_text("Say how each need will be checked")
            cur = rail.locator("[data-testid=guide-current]")
            if cur.count():
                cur.scroll_into_view_if_needed()
            w.shot("guide_week2_needs_checked", target=rail)
            week(5)
            pick("Build the test plan and close the gaps")
            expect(rail).to_contain_text("Build the test plan and close the gaps")
            pg.keyboard.press("Alt+h")
            pg.wait_for_timeout(400)
            w.shot("guide_week5_test_plan_help", target=rail)
            pg.keyboard.press("Alt+h")
        browser.close()
    (out / "axe.json").write_text(json.dumps(axe_results, indent=2), encoding="utf-8")
    if w.errors:
        print("page errors:", *w.errors, sep="\n  ")
    print(f"study {sid}: {w.n} steps; axe violations: {sum(len(v) for v in axe_results.values())}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:5173")
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--out", default="docs/plan_2027-01/spacecdf_verification")
    ap.add_argument("--axe", default=None, help="path to axe.min.js (axe-core)")
    a = ap.parse_args()
    sys.exit(run(a.base, a.api, Path(a.out), a.axe))
