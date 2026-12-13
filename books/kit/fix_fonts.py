#!/usr/bin/env python3
"""Clear the TrueType OVERLAP_SIMPLE / OVERLAP_COMPOUND flags that Acrobat rejects.

Montserrat (like Raleway and Arimo) is published as a variable font; its static TTF cuts set the
OVERLAP_SIMPLE flag (bit 6 of every simple glyph's first point) and OVERLAP_COMPOUND (bit 10 of
component flags). Acrobat then reports "Cannot extract the embedded font ... Some characters may
not display or print correctly", while every other viewer is fine. The flags only matter to some
Apple rasterisers' anti-aliasing; clearing them leaves the outlines unchanged.

    python3 fix_fonts.py files FONT.ttf ...      # fix font files in place
    python3 fix_fonts.py pdf IN.pdf [...]        # fix every embedded TrueType font in finished PDFs, in place
    python3 fix_fonts.py check IN.pdf [...]      # report embedded fonts that still carry the flags
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

SIMPLE, COMPOUND = 0x40, 0x400


def clear_flags(font: TTFont) -> int:
    """Clear the flags in a loaded font; return how many glyphs changed."""
    if "glyf" not in font:
        return 0
    g = font["glyf"]
    changed = 0
    for name in font.getGlyphOrder():
        gl = g[name]
        if gl.numberOfContours > 0:
            if any(f & SIMPLE for f in gl.flags):
                gl.flags = type(gl.flags)([f & ~SIMPLE for f in gl.flags]) if not isinstance(gl.flags, list) else [f & ~SIMPLE for f in gl.flags]
                changed += 1
        elif gl.isComposite():
            hit = False
            for c in gl.components:
                if c.flags & COMPOUND:
                    c.flags &= ~COMPOUND
                    hit = True
            changed += hit
    return changed


def has_flags(data: bytes) -> int:
    try:
        f = TTFont(io.BytesIO(data))
    except Exception:
        return 0
    if "glyf" not in f:
        return 0
    g = f["glyf"]
    n = 0
    for name in f.getGlyphOrder():
        gl = g[name]
        if gl.numberOfContours > 0 and any(fl & SIMPLE for fl in gl.flags):
            n += 1
        elif gl.isComposite() and any(c.flags & COMPOUND for c in gl.components):
            n += 1
    return n


def fix_bytes(data: bytes) -> bytes | None:
    f = TTFont(io.BytesIO(data))
    if not clear_flags(f):
        return None
    out = io.BytesIO()
    f.save(out)
    return out.getvalue()


def fix_files(paths: list[str]) -> None:
    for p in paths:
        f = TTFont(p)
        n = clear_flags(f)
        if n:
            f.save(p)
        print(f"{p}: {n} glyphs cleared")


def _font_streams(writer):
    """(font name, FontFile2 stream object, descriptor) for every embedded TrueType font."""
    from pypdf.generic import IndirectObject
    seen = set()
    for obj_ref in range(1, len(writer._objects) + 1):
        try:
            obj = writer.get_object(obj_ref)
        except Exception:
            continue
        if not hasattr(obj, "get") or obj.get("/Type") != "/FontDescriptor" or "/FontFile2" not in obj:
            continue
        ref = obj.raw_get("/FontFile2")
        key = ref.idnum if isinstance(ref, IndirectObject) else id(ref)
        if key in seen:
            continue
        seen.add(key)
        yield str(obj.get("/FontName")), obj["/FontFile2"].get_object()


def _book_for(path: str):
    """(title, lang) from books/series.yaml for a PDF named after a volume's pdf stem."""
    try:
        import series
    except Exception:
        return None
    stem = Path(path).stem.removesuffix("_print")
    for v in series.register().get("volumes", []):
        for lang, name in (v.get("pdf") or {}).items():
            if name == stem:
                return series.t(v["title"], lang), lang
        rev = v.get("revision") or {}
        for lang, name in (rev.get("pdf") or {}).items():
            if name == stem:       # a revision under review: the title says so
                return f"{series.t(v['title'], lang)} ({series.t(rev['label'], lang)})", lang
    return None


def _renest_headings(top) -> int:
    """Retag a heading that skips a level (H1 then H3) as the next level down. Tags only: the
    page looks the same, a screen reader's heading list stops jumping."""
    from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject, NameObject
    last, changed, stack = 0, 0, [top]
    order = []
    def walk(n):
        n = n.get_object() if isinstance(n, IndirectObject) else n
        if isinstance(n, ArrayObject):
            for k in n:
                walk(k)
        elif isinstance(n, DictionaryObject):
            s = str(n.get("/S", ""))
            if len(s) == 3 and s.startswith("/H") and s[2] in "123456":
                order.append(n)
            if "/K" in n:
                walk(n["/K"])
    walk(top)
    shifts: list[tuple[int, int]] = []          # (original level that opened the shift, levels to lift)
    for n in order:
        orig = int(str(n["/S"])[2])
        while shifts and orig < shifts[-1][0]:
            shifts.pop()
        lvl = orig - (shifts[-1][1] if shifts else 0)
        if last and lvl > last + 1:
            shifts.append((orig, orig - (last + 1)))
            lvl = last + 1
        if lvl != orig:
            n[NameObject("/S")] = NameObject(f"/H{lvl}")
            changed += 1
        last = lvl
    return changed


def doc_props(w, path: str) -> list[str]:
    """Accessibility basics Acrobat checks: title shown in the window, primary language, tab order."""
    from pypdf.generic import BooleanObject, DictionaryObject, NameObject, TextStringObject
    done = []
    root = w._root_object
    book = _book_for(path)
    meta = w.metadata or {}
    if book and not meta.get("/Title"):
        w.add_metadata({"/Title": book[0]})
        done.append("title")
    if book and "/Lang" not in root:
        root[NameObject("/Lang")] = TextStringObject(book[1])
        done.append("lang")
    vp = root.get("/ViewerPreferences")
    vp = vp.get_object() if vp is not None else DictionaryObject()
    if not vp.get("/DisplayDocTitle"):
        vp[NameObject("/DisplayDocTitle")] = BooleanObject(True)
        root[NameObject("/ViewerPreferences")] = vp
        done.append("DisplayDocTitle")
    st = root.get("/StructTreeRoot")
    if st is not None:
        k = _renest_headings(st.get_object().get("/K"))
        if k:
            done.append(f"heading levels on {k} tags")
    n = 0
    for page in w.pages:
        if page.get("/Tabs") != "/S":
            page[NameObject("/Tabs")] = NameObject("/S")
            n += 1
    if n:
        done.append(f"tab order on {n} pages")
    return done


def fix_pdfs(paths: list[str], write: bool = True) -> int:
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, NumberObject
    remaining = 0
    for p in paths:
        w = PdfWriter(clone_from=PdfReader(p))
        fixed = []
        for name, stream in _font_streams(w):
            data = stream.get_data()
            n = has_flags(data)
            if not n:
                continue
            if not write:
                remaining += 1
                fixed.append(f"{name} ({n} glyphs)")
                continue
            new = fix_bytes(data)
            if new:
                stream.set_data(new)
                stream[NameObject("/Length1")] = NumberObject(len(new))
                fixed.append(name)
        props = doc_props(w, p) if write else []
        if write and (fixed or props):
            tmp = Path(p).with_suffix(".fixtmp.pdf")
            with open(tmp, "wb") as fh:
                w.write(fh)
            tmp.replace(p)
        label = "fixed" if write else "still flagged"
        print(f"{Path(p).name}: {label} {len(fixed)} font(s)" + (f": {', '.join(fixed[:6])}" if fixed else "")
              + (f"; set {', '.join(props)}" if props else ""))
    return remaining


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("files", "pdf", "check"):
        raise SystemExit(__doc__)
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "files":
        fix_files(args)
    elif mode == "pdf":
        fix_pdfs(args, write=True)
    else:
        sys.exit(1 if fix_pdfs(args, write=False) else 0)
