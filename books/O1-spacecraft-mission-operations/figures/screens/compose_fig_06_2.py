"""Lay out the four MCS captures (/tmp/p_{ovr,eps,par,trd}_{en,fr}.png from capture_mcs_panels.py)
as Figure 6.2, 2 x 2 with labels (a)-(d). Crop boxes are CSS px of the captured panels (2x images)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
FONT = HERE.parents[3] / "design/docs/assets/fonts/Montserrat-SemiBold.ttf"
def build(lang, src="/tmp"):
    S = 2
    ovr = Image.open(f"{src}/p_ovr_{lang}.png").crop((222*S, 150*S, 870*S, 543*S))   # spacecraft block
    eps = Image.open(f"{src}/p_eps_{lang}.png").crop((0, 30*S, 1056*S, 616*S))        # power flow
    par = Image.open(f"{src}/p_par_{lang}.png"); par = par.crop((70*S, 40*S, par.width, par.height))  # no ID column
    trd = Image.open(f"{src}/p_trd_{lang}.png").crop((0, 30*S, 1196*S, 991*S))        # trend chart
    W, gap, lab = 1500, 60, 70
    fitw = lambda im, w: im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    fith = lambda im, h: im.resize((round(im.width*h/im.height), h), Image.LANCZOS)
    ovr, eps = fitw(ovr, W), fitw(eps, W); r1 = max(ovr.height, eps.height)
    par, trd = fitw(par, W), fith(trd, r1)
    if trd.width > W: trd = fitw(trd, W)
    r2 = max(par.height, trd.height)
    c = Image.new("RGB", (2*W+gap, lab+r1+gap+lab+r2), "white"); d = ImageDraw.Draw(c)
    f = ImageFont.truetype(str(FONT), 44)
    def put(im, x, y, t):
        d.text((x, y), t, font=f, fill="#1a1a1a"); c.paste(im, (x, y+lab))
        d.rectangle([x, y+lab, x+im.width-1, y+lab+im.height-1], outline="#9a9a9a", width=2)
    put(ovr, 0, 0, "(a)"); put(eps, W+gap, 0, "(b)")
    put(par, 0, lab+r1+gap, "(c)"); put(trd, W+gap, lab+r1+gap, "(d)")
    out = HERE.parent / "out" / f"fig_b2_06_2_mcs_displays{'' if lang == 'en' else '_fr'}.png"
    c.save(out, optimize=True); print(out, c.size)
if __name__ == "__main__":
    for l in ("en", "fr"): build(l)
