#!/usr/bin/env python3
"""Render every inline <svg> block of one or more chapter files to PNG, the way
the book renders them (WeasyPrint, bundled Montserrat as the SVG sans-serif).

    python3 render_svg.py ../chapters/08_*.md ../fr/chapters/08_*.md
    -> /tmp/svg_render/<chapter-stem>_<k>.png   (k = 1-based block index)
"""
import pathlib, re, subprocess, sys

FONTS = (pathlib.Path(__file__).resolve().parents[2] / "assets" / "fonts").as_uri()
OUT = pathlib.Path("/tmp/svg_render"); OUT.mkdir(exist_ok=True)
CSS = f"""
@font-face {{ font-family: Montserrat; src: url({FONTS}/Montserrat-Regular.ttf); font-weight: 400; }}
@font-face {{ font-family: Montserrat; src: url({FONTS}/Montserrat-SemiBold.ttf); font-weight: 600; }}
@font-face {{ font-family: Montserrat; src: url({FONTS}/Montserrat-Bold.ttf); font-weight: 700; }}
@page {{ size: 150mm 200mm; margin: 5mm; }}
svg {{ max-width: 100%; height: auto; }}
svg text {{ font-family: Montserrat, sans-serif; }}
"""

def main(paths):
    from weasyprint import HTML
    for p in map(pathlib.Path, paths):
        tag = ("fr_" if "fr" in p.resolve().parts else "") + p.stem
        for k, svg in enumerate(re.findall(r"<svg[\s\S]*?</svg>", p.read_text(encoding="utf-8"), re.I), 1):
            pdf = OUT / f"{tag}_{k}.pdf"
            HTML(string=f"<html><head><style>{CSS}</style></head><body>{svg}</body></html>").write_pdf(pdf)
            subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(pdf), str(OUT / f"{tag}_{k}")], check=True)
            print(OUT / f"{tag}_{k}.png")

if __name__ == "__main__":
    main(sys.argv[1:])
