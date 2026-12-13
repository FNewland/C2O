#!/usr/bin/env python3
"""Screenshot walk of the class-crew screens (WP5, winter 2027).

Not a pytest module: run it by hand against a local simulator and MCS that read
the shared registry fixture at week 10 (Garnet on console, Grey observing):

    cd sim
    smo-simulator --config configs/eosat1 --host 127.0.0.1 --port 8080 --no-vr --ui modern &
    SMO_SEATS=iap SMO_IAP_VERIFY=0 SMO_INSTRUCTORS=instructor.demo@c2o.live \\
    SMO_REGISTRY_FIXTURE=../shared/registry_fixture.json SMO_REGISTRY_NOW=2027-03-22T21:40:00Z \\
    SMO_OPS_DIR=/tmp/wp5/ops smo-mcs --config configs/eosat1/ --port 9090 --host 127.0.0.1 \\
        --connect 127.0.0.1:8002 --tc-port 8001 --ui modern &
    python tests/test_e2e_browser/ops_seats_walk.py ../docs/plan_2027-01/ops_seats

Each browser context sends the IAP e-mail header of one invented person of the
fixture (SMO_IAP_VERIFY=0 trusts it, marked unverified, on a laptop only).
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

MCS = "http://127.0.0.1:9090"
SIM = "http://127.0.0.1:8080"
HDR = "X-Goog-Authenticated-User-Email"
WEI, CHLOE, SAM, PROF = ("wei.zhang@c2o.live", "chloe.berube@c2o.live", "sam.lee@c2o.live",
                         "instructor.demo@c2o.live")
COMBOS = [("en", "dark"), ("fr", "light"), ("en", "light"), ("fr", "dark")]


def post(path, body, who):
    req = urllib.request.Request(MCS + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", HDR: f"accounts.google.com:{who}"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b"{}")


def soft_wait(pg, sel, timeout=60000):
    """The console fills the position list once its catalogues load (slow on a busy machine)."""
    try:
        pg.wait_for_selector(sel, state="attached", timeout=timeout)
    except Exception:  # noqa: BLE001 -- take the screenshot anyway; it shows what loaded
        pass


def ctx_for(browser, who, lang, theme):
    ctx = browser.new_context(viewport={"width": 1440, "height": 900},
                              extra_http_headers={HDR: f"accounts.google.com:{who}"})
    ctx.add_init_script(f"""try{{localStorage.setItem('c2o.lang','{lang}');
      localStorage.setItem('mcs.theme','{theme}');}}catch(e){{}}
      document.documentElement.setAttribute('data-theme','{theme}');""")
    return ctx


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    # the scene: Wei holds the TT&C key; Chloé (same position) is building a command
    post("/api/seats/claim", {"position": "ttc"}, WEI)
    with sync_playwright() as p:
        b = p.chromium.launch()
        only = [tuple(x.split("_")) for x in sys.argv[2:]]
        for lang, theme in (only or COMBOS):
            tag = f"{lang}_{theme}"
            # 1. operator view
            post("/api/seats/preparing", {"position": "ttc", "command": "TTC_SET_TX_POWER", "on": True}, CHLOE)
            c = ctx_for(b, WEI, lang, theme)
            pg = c.new_page()
            pg.goto(MCS + "/", wait_until="domcontentloaded")
            pg.wait_for_selector("#crew-bar:not([hidden])", timeout=60000)
            soft_wait(pg, "#pos-select option")
            time.sleep(3)
            pg.screenshot(path=str(out / f"operator_{tag}.png"))
            c.close()
            # 2. observer view with a comment
            c = ctx_for(b, SAM, lang, theme)
            pg = c.new_page()
            pg.goto(MCS + "/", wait_until="domcontentloaded")
            pg.wait_for_selector('#crew-bar [data-crew="panel"]', timeout=60000)
            soft_wait(pg, "#pos-select option")
            time.sleep(3)
            pg.click('#crew-bar [data-crew="panel"]')
            pg.check('input[name="crew-tag"][value="C"]')
            pg.fill("#crew-happened", "Le FD a lancé le scrutin avant l’acquisition du signal" if lang == "fr"
                    else "FD called the poll before TT&C reported carrier lock")
            pg.fill("#crew-did", "Répété au signal" if lang == "fr" else "TT&C asked for a repeat after lock")
            pg.fill("#crew-effect", "Trente secondes perdues" if lang == "fr" else "Thirty seconds lost before the boot command")
            pg.click('#crew-form button[type="submit"]')
            pg.wait_for_selector("#crew-panel li .tag-chip", timeout=10000)
            time.sleep(1.5)
            pg.screenshot(path=str(out / f"observer_{tag}.png"))
            if theme == "light":
                ex = c.new_page()
                ex.goto(MCS + f"/api/seats/export/observation?lang={lang}")
                ex.screenshot(path=str(out / f"observation_log_{lang}.png"), full_page=True)
            c.close()
            # 3. instructor station, Crew view
            c = ctx_for(b, PROF, lang, theme)
            pg = c.new_page()
            pg.goto(SIM + "/", wait_until="domcontentloaded")
            pg.wait_for_selector('[data-tab="crew"]', timeout=60000)
            pg.click('[data-tab="crew"]')
            pg.wait_for_selector("#class-crew .cc table", timeout=60000)
            time.sleep(2)
            pg.screenshot(path=str(out / f"instructor_{tag}.png"))
            pg.locator("#class-crew").screenshot(path=str(out / f"instructor_panel_{tag}.png"))
            c.close()
        b.close()


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "ops_seats"))
