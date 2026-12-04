"""portal_icons.py: the line icons and the hero picture of the C2O welcome page.

All icons are 24 x 24 outline drawings in ``currentColor`` (1.6 px stroke,
round caps), collected in one hidden ``<svg>`` sprite written once per page;
``use(name)`` draws one. Every icon on the page is decorative: the tool name
next to it says what it is, so each ``<svg>`` is ``aria-hidden`` and not
focusable. The hero picture (an orbit with the seven lifecycle stages on it)
is decorative too.

Colours come from design-system tokens only (``currentColor`` and
``var(--...)``); nothing here introduces a hex value.

GPL-3.0, like the rest of sim/.
"""
from __future__ import annotations

import html

#: name -> SVG body (paths in a 0 0 24 24 box).
ICONS: dict[str, str] = {
    # lifecycle and hubs
    "concept": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
    "tools": '<rect x="3.5" y="3.5" width="7" height="7" rx="1"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><rect x="3.5" y="13.5" width="7" height="7" rx="1"/><path d="M17 13.5v7M13.5 17h7"/>',
    "review": '<path d="M9 4h6v3H9z"/><path d="M15 5.5h2.5v15h-11v-15H9"/><path d="M9.5 13l2 2 3.5-4"/>',
    # detailed design
    "req": '<path d="M5 4.5h14v15H5z"/><path d="M8 9l1.2 1.2L11.5 8M8 14.5l1.2 1.2 2.3-2.2M13.5 9.5H16M13.5 15H16"/>',
    "struct": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
    "mesh": '<path d="M3.5 19.5L12 4l8.5 15.5z"/><path d="M7.8 11.8h8.4M12 19.5l-4.2-7.7M12 19.5l4.2-7.7"/>',
    "thermal": '<path d="M10 4.5a2 2 0 0 1 4 0v9.3a4 4 0 1 1-4 0z"/><path d="M12 9v7"/><path d="M17.5 6h2M17.5 9.5h2"/>',
    "power": '<rect x="3.5" y="7" width="15" height="10" rx="1.5"/><path d="M20.5 10.5v3"/><path d="M11.5 9l-2 3.2h3L10.5 15"/>',
    "attitude": '<circle cx="12" cy="12" r="8"/><ellipse cx="12" cy="12" rx="8" ry="3"/><path d="M12 4v16"/>',
    "gnc": '<circle cx="12" cy="12" r="7.5"/><circle cx="12" cy="12" r="3"/><path d="M12 2.5v4M12 17.5v4M2.5 12h4M17.5 12h4"/>',
    "dv": '<ellipse cx="12" cy="13" rx="8.5" ry="5.5"/><path d="M16 4.5l3 .5-.6 3"/><path d="M8 6.2A9 9 0 0 1 19 5"/><circle cx="3.5" cy="13" r="1.3"/>',
    "orbenv": '<circle cx="12" cy="12" r="5"/><path d="M4.5 9.5a8 8 0 0 1 15 0M4.5 14.5a8 8 0 0 0 15 0"/><path d="M2.5 7a11 11 0 0 1 19 0" stroke-dasharray="2 2.5"/>',
    "radiation": '<circle cx="12" cy="12" r="1.8"/><path d="M12 3.5a8.5 8.5 0 0 1 7.4 4.3L14 11M12 3.5a8.5 8.5 0 0 0-7.4 4.3L10 11M5 16.5a8.5 8.5 0 0 0 14 0L13 13.4h-2z"/>',
    "mmod": '<circle cx="15.5" cy="15.5" r="4"/><path d="M3 3l8.5 8.5M7 3.5l5.5 5.5M3.5 7l5.5 5.5"/>',
    "antenna": '<path d="M5 10a7 7 0 0 0 9 9z"/><path d="M9.5 14.5L13 11"/><path d="M14 6.5a4 4 0 0 1 3.5 3.5M14.5 3a7.5 7.5 0 0 1 6.5 6.5"/><path d="M8 18l-2.5 3h6"/>',
    "camera": '<rect x="3" y="6.5" width="18" height="12.5" rx="1.5"/><circle cx="12" cy="12.8" r="3.6"/><path d="M8.5 6.5l1.5-2.5h4l1.5 2.5"/>',
    "shield": '<path d="M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z"/><path d="M8.8 12.2l2.2 2.2 4.2-4.4"/>',
    # build
    "pcb": '<rect x="6" y="6" width="12" height="12" rx="1"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 2.5V6M15 2.5V6M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>',
    "harness": '<path d="M3 7h4v4H3zM17 13h4v4h-4z"/><path d="M7 8c5 0 5 7 10 7M7 10c4 0 4 3 10 3"/>',
    "fpga": '<rect x="5" y="5" width="14" height="14" rx="1"/><path d="M9.7 5v14M14.3 5v14M5 9.7h14M5 14.3h14"/>',
    "code": '<path d="M8.5 7.5L4 12l4.5 4.5M15.5 7.5L20 12l-4.5 4.5M13.5 5l-3 14"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M5.5 18.5l2.1-2.1M16.4 7.6l2.1-2.1"/><circle cx="12" cy="12" r="6.2"/>',
    # test
    "loop": '<path d="M5 12a7 7 0 0 1 12-4.9M19 12a7 7 0 0 1-12 4.9"/><path d="M17.5 3.5v4h-4M6.5 20.5v-4h4"/><path d="M10.5 10L9 12l1.5 2M13.5 10l1.5 2-1.5 2"/>',
    "wave": '<path d="M2.5 12c1.5-6 3-6 4.5 0s3 6 4.5 0 3-6 4.5 0 3 6 4.5 0"/><path d="M2.5 20.5h19"/>',
    "ait": '<path d="M9.5 3.5h5M10.5 3.5v5.2L5 18.5A1.5 1.5 0 0 0 6.3 20.5h11.4a1.5 1.5 0 0 0 1.3-2L13.5 8.7V3.5"/><path d="M7.5 14.5h9"/>',
    # launch and review
    "launch": '<path d="M12 2.5c3 2.5 4.5 6 4.5 10.5v3h-9v-3C7.5 8.5 9 5 12 2.5z"/><circle cx="12" cy="9.5" r="1.6"/><path d="M7.5 13L5 16v3l2.5-2.5M16.5 13l2.5 3v3l-2.5-2.5M10.5 19v2.5M13.5 19v2.5"/>',
    "scale": '<path d="M12 3.5v17M7 20.5h10M4.5 7h15"/><path d="M4.5 7L2 13a2.6 2.6 0 0 0 5 0zM19.5 7L17 13a2.6 2.6 0 0 0 5 0z"/>',
    # operations
    "ops": '<rect x="2.5" y="4" width="19" height="13" rx="1.5"/><path d="M8.5 21h7M12 17v4"/><path d="M5.5 12.5l2.5-3 2.5 2 3-4.5 2.5 3.5 2.5-1"/>',
    "plan": '<rect x="3.5" y="5" width="17" height="15.5" rx="1.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M7 13.5h3M7 17h6M13 13.5h4"/>',
    "wall": '<rect x="2" y="3.5" width="20" height="12.5" rx="1"/><path d="M12 16v4.5M7.5 20.5h9"/><path d="M8 3.5v12.5M16 3.5v12.5"/>',
    "radio": '<circle cx="12" cy="12" r="1.8"/><path d="M8.3 8.3a5.2 5.2 0 0 0 0 7.4M15.7 8.3a5.2 5.2 0 0 1 0 7.4M5.4 5.4a9.3 9.3 0 0 0 0 13.2M18.6 5.4a9.3 9.3 0 0 1 0 13.2"/>',
    "chart": '<path d="M3.5 3.5v17h17"/><path d="M7 15l3.5-4.5 3 2.5 5-7"/>',
    "orbit": '<ellipse cx="12" cy="12" rx="9.5" ry="5" transform="rotate(-25 12 12)"/><circle cx="12" cy="12" r="2.6"/><circle cx="19.2" cy="7.6" r="1.4"/>',
    "book": '<path d="M5 4.5A1.5 1.5 0 0 1 6.5 3H19v15H6.5A1.5 1.5 0 0 0 5 19.5z"/><path d="M5 19.5A1.5 1.5 0 0 0 6.5 21H19v-3"/><path d="M9 7.5h6"/>',
    # instructor
    "sliders": '<path d="M4 6.5h16M4 12h16M4 17.5h16"/><circle cx="9" cy="6.5" r="2" fill="var(--s1)"/><circle cx="15.5" cy="12" r="2" fill="var(--s1)"/><circle cx="7" cy="17.5" r="2" fill="var(--s1)"/>',
    "script": '<path d="M6 3.5h9l3.5 3.5v13.5H6z"/><path d="M15 3.5V7h3.5"/><path d="M9 11h6.5M9 14.5h6.5M9 18h3.5"/>',
    "satwarn": '<rect x="9" y="9" width="6" height="6" rx=".5"/><path d="M2.5 9.5h5v5h-5zM16.5 9.5h5v5h-5zM7.5 12H9M15 12h1.5"/><path d="M12 2.5l3.5 5h-7z"/>',
    # learning and misc
    "play": '<rect x="2.5" y="4.5" width="19" height="15" rx="2"/><path d="M10 9v6l5-3z"/>',
    "drafts": '<path d="M4 5a1.5 1.5 0 0 1 1.5-1.5H11v16H5.5A1.5 1.5 0 0 0 4 21z"/><path d="M20 5a1.5 1.5 0 0 0-1.5-1.5H13v16h5.5A1.5 1.5 0 0 1 20 21z"/><path d="M15.5 8h2M15.5 11h2M6.5 8h2"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="1.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/><path d="M12 14.5v2.5"/>',
    "arrow": '<path d="M4.5 12h14M13.5 7l5 5-5 5"/>',
    "loopback": '<path d="M20 7.5H9a5 5 0 0 0 0 10h6"/><path d="M16 4l4 3.5-4 3.5"/>',
}


def sprite() -> str:
    """One hidden sprite with every icon as a <symbol id="i-<name>">."""
    syms = "".join(
        f'<symbol id="i-{n}" viewBox="0 0 24 24">{body}</symbol>' for n, body in ICONS.items())
    return ('<svg class="pt-sprite" aria-hidden="true" focusable="false" '
            'xmlns="http://www.w3.org/2000/svg" width="0" height="0" '
            'style="position:absolute;width:0;height:0;overflow:hidden">'
            '<defs>' + syms + '</defs></svg>')


def use(name: str, cls: str = "pt-ic") -> str:
    """A decorative icon (hidden from assistive technology)."""
    if name not in ICONS:
        raise KeyError(f"no portal icon {name!r}")
    return (f'<svg class="{html.escape(cls)}" aria-hidden="true" focusable="false" '
            f'viewBox="0 0 24 24"><use href="#i-{html.escape(name)}"/></svg>')


def hero_picture(stage_keys: tuple[str, ...]) -> str:
    """The hero picture: the Earth, an orbit, the spacecraft, and one dot per
    lifecycle stage along the orbit, in the stage colours (``.st-<key>``).
    Purely decorative: the lifecycle itself is the list below it."""
    import math
    cx, cy, rx, ry, tilt = 200.0, 150.0, 150.0, 62.0, -14.0
    t = math.radians(tilt)

    def at(a: float) -> tuple[float, float]:
        x, y = rx * math.cos(a), ry * math.sin(a)
        return (cx + x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t))

    n = len(stage_keys)
    dots = []
    # Stages run along the near (lower) half of the orbit, left to right.
    for i, k in enumerate(stage_keys):
        a = math.radians(168 - i * (156 / max(1, n - 1)))
        x, y = at(a)
        dots.append(f'<g class="st-{html.escape(k)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="9" '
                    f'class="pt-hero-dot"/><text x="{x:.1f}" y="{y + 3.6:.1f}" '
                    f'class="pt-hero-num">{i + 1}</text></g>')
    sx, sy = at(math.radians(-62))
    return (
        '<svg class="pt-hero-pic" viewBox="0 0 400 260" aria-hidden="true" focusable="false">'
        # stars
        '<g class="pt-hero-stars">'
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in (
            (30, 30, 1.2), (82, 64, .9), (140, 22, 1.1), (262, 18, .9), (330, 46, 1.3),
            (372, 104, .9), (24, 120, .8), (352, 214, 1.1), (60, 228, .9), (300, 240, .8)))
        + '</g>'
        # Earth, with two latitude lines
        f'<circle cx="{cx}" cy="{cy}" r="54" class="pt-hero-earth"/>'
        f'<path d="M{cx - 50} {cy - 18}q50 14 100 0M{cx - 53} {cy + 8}q53 14 106 0" '
        'class="pt-hero-lat"/>'
        f'<path d="M{cx - 8} {cy - 52}c-22 26-22 78 0 104" class="pt-hero-lat"/>'
        # the orbit: far half behind (dashed), near half in front
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({tilt} {cx} {cy})" '
        'class="pt-hero-orbit"/>'
        # the spacecraft on the far side of the orbit
        f'<g class="pt-hero-sat" transform="translate({sx:.1f} {sy:.1f}) rotate(-14)">'
        '<rect x="-6" y="-6" width="12" height="12" rx="1"/>'
        '<rect x="-25" y="-4" width="15" height="8"/><rect x="10" y="-4" width="15" height="8"/>'
        '<path d="M-10 0h4M6 0h4M0 -6v-5"/></g>'
        + "".join(dots) +
        '</svg>')
