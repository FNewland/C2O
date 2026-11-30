from PIL import ImageFont
_c = {}
def W(text, size=15, bold=False, mono=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("Mono" if mono else ("-Bold" if bold else ""))
    k = (p, size)
    if k not in _c: _c[k] = ImageFont.truetype(p, 100)
    return _c[k].getlength(text) * size / 100
def wrap(text, width, size=15):
    words = text.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if W(t, size) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines
def sub(base, s, size=14.4):
    return f'{base}<tspan dy="4" font-size="{size}">{s}</tspan><tspan dy="-4">​</tspan>'
