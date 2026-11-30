"""figcheck.py — automatic checks on a vector diagram PDF as it will print in the reformatted book.

    python3 figcheck.py svg/ch07_d02.pdf [more.pdf ...]   (add --json for machine output)

The book's text block is 4.43 in (319 pt) wide and every diagram is placed at \\linewidth, so the
diagram is scaled by 319 / (PDF width). Reports, at that print size:
  * min / median font size in pt (target: every label >= 7.0 pt; body labels ~7.5-8.5 pt)
  * text-on-text collisions (two words whose boxes overlap)
  * strokes passing through a word (a line or curve segment crossing a label's box)
  * text clipped by, or within 1 pt of, the page edge
It is a flagger: a stroke that is an underline or a deliberate leader into a label can be a false
positive. Look at the rendered figure before changing anything.
"""
import sys, json, itertools
import pdfplumber

TEXT_W = 319.0
MIN_PT = 7.0


def words_of(page):
    ws = page.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=["size"])
    return ws


def seg_hits_box(p, q, box, pad=0.8):
    """Does segment p-q pass through the interior of box (x0,top,x1,bottom) shrunk by pad?"""
    x0, t, x1, b = box[0] + pad, box[1] + pad, box[2] - pad, box[3] - pad
    if x1 <= x0 or b <= t:
        return False
    # Liang-Barsky clip
    dx, dy = q[0] - p[0], q[1] - p[1]
    u0, u1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - t), (dy, b - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            r = qq / pp
            if pp < 0:
                u0 = max(u0, r)
            else:
                u1 = min(u1, r)
            if u0 > u1:
                return False
    return (u1 - u0) * (dx * dx + dy * dy) ** 0.5 > 1.5   # ignore grazing contacts


def check(pdf_path):
    out = {"file": pdf_path}
    with pdfplumber.open(pdf_path) as pdf:
        pg = pdf.pages[0]
        s = TEXT_W / float(pg.width)
        out["scale"] = round(s, 3)
        ws = words_of(pg)
        sizes = [w["size"] * s for w in ws]
        out["n_words"] = len(ws)
        if sizes:
            ss = sorted(sizes)
            out["min_pt"] = round(ss[0], 2)
            out["median_pt"] = round(ss[len(ss) // 2], 2)
            out["small"] = sorted({(w["text"], round(w["size"] * s, 1)) for w in ws if w["size"] * s < MIN_PT - 0.05})[:40]
        coll = []
        for a, b in itertools.combinations(ws, 2):
            ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            oy = min(a["bottom"], b["bottom"]) - max(a["top"], b["top"])
            if ox > 0.6 and oy > 0.25 * min(a["bottom"] - a["top"], b["bottom"] - b["top"]):
                coll.append((a["text"], b["text"], round(a["x0"]), round(a["top"])))
        out["text_collisions"] = coll
        segs = []
        for ln in pg.lines:
            pts = ln.get("pts")
            if pts and len(pts) >= 2:   # keep the true direction of diagonal lines
                segs += list(zip(pts[:-1], pts[1:]))
            else:
                segs.append(((ln["x0"], ln["top"]), (ln["x1"], ln["bottom"])))
        for cv in pg.curves:
            pts = cv.get("pts") or []
            segs += list(zip(pts[:-1], pts[1:]))
        for r in pg.rects:
            x0, t, x1, b = r["x0"], r["top"], r["x1"], r["bottom"]
            segs += [((x0, t), (x1, t)), ((x1, t), (x1, b)), ((x1, b), (x0, b)), ((x0, b), (x0, t))]
        crossed = []
        for w in ws:
            box = (w["x0"], w["top"], w["x1"], w["bottom"])
            # a fully-filled background box behind the word is fine; we only test stroke segments
            if any(seg_hits_box(p, q, box) for p, q in segs):
                crossed.append((w["text"], round(w["x0"]), round(w["top"])))
        out["stroke_through_text"] = crossed
        W, H = float(pg.width), float(pg.height)
        out["edge_clip"] = [(w["text"], round(w["x0"]), round(w["top"])) for w in ws
                            if w["x0"] < 1 or w["top"] < 1 or w["x1"] > W - 1 or w["bottom"] > H - 1]
    out["ok"] = (out.get("min_pt", 99) >= MIN_PT - 0.05 and not out["text_collisions"]
                 and not out["edge_clip"])
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    res = [check(p) for p in args]
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        for r in res:
            flag = "OK " if r["ok"] else "FIX"
            print(f"{flag} {r['file']}: min {r.get('min_pt')} pt, median {r.get('median_pt')} pt, "
                  f"collisions {len(r['text_collisions'])}, strokes-through-text {len(r['stroke_through_text'])}, "
                  f"edge {len(r['edge_clip'])}")
            for k in ("text_collisions", "stroke_through_text", "edge_clip"):
                if r[k]:
                    print(f"     {k}: {r[k][:12]}")
