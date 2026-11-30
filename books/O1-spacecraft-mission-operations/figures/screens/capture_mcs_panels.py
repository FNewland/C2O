import asyncio, json
from playwright.async_api import async_playwright
CARD = "xpath=ancestor::*[contains(@class,'card') or contains(@class,'panel')][1]"
async def boxes_and_shots(pg, lang, boxes=None):
    out = {}
    async def cap(key, heading, tab=None, prep=None):
        if tab:
            await pg.get_by_text(tab, exact=True).first.click(); await pg.wait_for_timeout(3500)
        if prep: await prep()
        if boxes is None:
            el = pg.get_by_text(heading, exact=True).first.locator(CARD)
            await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(1200)
            out[key] = await el.bounding_box()
            await el.screenshot(path=f"/tmp/p_{key}_{lang}.png")
    async def trend_prep():
        s = pg.locator("select")
        await s.nth(9).select_option(index=3)  # 6 h
        opts = await s.nth(10).locator("option").all_inner_texts()
        lab = [o for o in opts if "(eps.bat_soc)" in o][0]
        await s.nth(10).select_option(label=lab)
        await pg.locator('#trnd-refresh').click()
        await pg.wait_for_timeout(5000)
    H = {"en": ["EOSAT-1 overview","Power flow","Parameters","Chart"],
         "fr": ["Vue d’ensemble EOSAT-1","Flux de puissance","Paramètres","Graphique"]}[lang]
    await cap("ovr", H[0], "OVR")
    await cap("eps", H[1], "EPS")
    await cap("par", H[2], None)
    await cap("trd", H[3], "TRD", trend_prep)
    return out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1600, "height": 1500}, device_scale_factor=2)
        await pg.goto("http://localhost:9090/"); await pg.wait_for_timeout(4000)
        await pg.get_by_role("button", name="Light").click(); await pg.wait_for_timeout(800)
        bx = await boxes_and_shots(pg, "en")
        json.dump(bx, open("/tmp/boxes.json","w")); print(bx)
        await pg.locator("button[data-lang=fr]").click(); await pg.wait_for_timeout(2500)
        print(await boxes_and_shots(pg, "fr"))
        await b.close()
asyncio.run(main())
