#!/usr/bin/env python3
"""EAN-13 (Bookland) barcodes for the four editions, as vector SVG.

    python3 make_barcodes.py      -> isbn_<13 digits>.svg beside this file

Standard EAN-13 geometry: module X = 0.33 mm (100 % magnification), bars 22.85 mm
high (guards extend 1.65 mm lower), quiet zones 11 X left and 7 X right, human-
readable digits below and "ISBN 978-…" above. Check digits are verified.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

ISBNS = {
    "978-1-0697553-2-2": "Concurrent Spacecraft Design (print)",
    "978-1-0697553-3-9": "Concurrent Spacecraft Design (electronic)",
    "978-1-0697553-4-6": "Conception concourante d'engins spatiaux (imprimé)",
    "978-1-0697553-5-3": "Conception concourante d'engins spatiaux (électronique)",
}

L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
G = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
R = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def check_digit(d12: str) -> int:
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d12))
    return (10 - s % 10) % 10


def modules(digits: str) -> tuple[str, set[int]]:
    """Bit string for the 95-module symbol and the set of guard-bar module indices."""
    first, left, right = int(digits[0]), digits[1:7], digits[7:]
    bits, guards = "101", set(range(0, 3))
    for c, p in zip(left, PARITY[first]):
        bits += (L if p == "L" else G)[int(c)]
    guards |= set(range(len(bits), len(bits) + 5)); bits += "01010"
    for c in right:
        bits += R[int(c)]
    guards |= set(range(len(bits), len(bits) + 3)); bits += "101"
    assert len(bits) == 95
    return bits, guards


def svg(isbn: str) -> str:
    digits = isbn.replace("-", "")
    assert len(digits) == 13 and check_digit(digits[:12]) == int(digits[12]), isbn
    bits, guards = modules(digits)
    X = 0.33                       # mm per module
    qz_l, qz_r = 11, 7
    top = 4.2                      # room for the "ISBN …" line
    bar_h, guard_ext = 21.0, 1.65    # normal bars; guard bars run 1.65 mm into the digit band
    W = (qz_l + 95 + qz_r) * X
    H = top + bar_h + 3.4
    rects = []
    i = 0
    while i < 95:
        if bits[i] == "1":
            j = i
            while j < 95 and bits[j] == "1":
                j += 1
            ext = guard_ext if i in guards else 0
            rects.append(f'<rect x="{(qz_l + i) * X:.3f}" y="{top:.3f}" width="{(j - i) * X:.3f}" '
                         f'height="{bar_h + ext:.3f}"/>')
            i = j
        else:
            i += 1
    fs = 2.75
    ty = top + bar_h + 2.55          # digit baseline, below the normal bars
    txt = [f'<text x="{(qz_l - 7) * X:.3f}" y="{ty:.3f}">{digits[0]}</text>']
    for k, c in enumerate(digits[1:7]):
        txt.append(f'<text x="{(qz_l + 3 + 7 * k + 3.5) * X:.3f}" y="{ty:.3f}" text-anchor="middle">{c}</text>')
    for k, c in enumerate(digits[7:]):
        txt.append(f'<text x="{(qz_l + 50 + 7 * k + 3.5) * X:.3f}" y="{ty:.3f}" text-anchor="middle">{c}</text>')
    head = f'<text x="{W / 2:.3f}" y="{top - 1.1:.3f}" text-anchor="middle" font-size="2.6">ISBN {isbn}</text>'
    # numbers sit in a white band under the bars (the bars stop above them except guards)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" '
            f'viewBox="0 0 {W:.3f} {H:.3f}">'
            f'<rect width="{W:.3f}" height="{H:.3f}" fill="#ffffff"/>'
            f'<g fill="#000000">{"".join(rects)}</g>'
            f'<g fill="#000000" font-family="DejaVu Sans Mono, monospace" font-size="{fs}">{head}{"".join(txt)}</g>'
            f'</svg>')


def main():
    for isbn in ISBNS:
        out = HERE / f"isbn_{isbn.replace('-', '')}.svg"
        out.write_text(svg(isbn), encoding="utf-8")
        print("OK", out.name)


if __name__ == "__main__":
    main()
