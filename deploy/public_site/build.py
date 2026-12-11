#!/usr/bin/env python3
"""build.py: the public C2O site (https://<domain>/), generated once and served as static files.

The owner's decision of 2026-12-06: what needs little computing is open without signing in,
and everything else says to contact him. This script writes that part as a self-contained
static tree for a Cloud Storage bucket (deploy/gcp/setup.sh "Public site"):

    /                       home: what C2O is, the seven lifecycle stages and their tools,
                            what is open here and what needs an account
    /tools/<key>/           tool guide, one page per tool (what it does, where it sits,
                            what it needs and produces, pictures from the worked example)
    /example/               the EOSAT-1 worked example: the thread, read only
    /example/<step>/        one step: cases, seeds, stored results with charts and tables,
                            approval, actions, notes
    /docs/                  documentation cleared for students (downloads.yaml) and videos
    /videos/<slug>/         one course video (only when --videos gives a published folder)
    /books/                 released volumes of books/series.yaml and their cleared e-books
    /access/                accounts and sign-in (also IAP's access-denied page)
    /fr/...                 the same pages in International French
    /404.html               the bucket's error page (both languages)
    /assets/                CSS, JS, fonts, chart library (content-hashed names)
    /files/                 PDFs and videos;  /data/  worked-example files

Sources (nothing else is read): sim/tools/portal_catalog.py, portal_icons.py, tool_frame.py and
the PAGE_CSS of portal.py; the tools French catalogue; tools/c2o_web (chain, i18n, runner,
mdrender, static/app.css, worked.css, viz/viz.js, viz/viz.css); tools/missions/eosat1 (checked
with c2o_core.mission, every file again against its SHA-256); smo_common/downloads.yaml;
books/series.yaml; the design system (smo_common/ui/design-system.css and fonts); and, only with
--videos, a folder published by video/ (c2ovideo build --publish).

Hard exclusions (audit(); the build fails on any): draft volumes, the draft library and anything
under a workspace folder; anything matching GNG1103 / "GNG 1103"; any file downloads.yaml
excludes or keeps for instructors; secrets, tokens, .env files; e-mail addresses other than the
contact address; personal names in approvals; absolute build paths; anything from deploy/ other
than this folder's own assets; repository files that git does not track; external URLs other
than the mailto link and the app/tools hosts; restrictive markings (EXPORT_CHECK_SPEC MK-03/04).

Usage (from the repository root; python3 with pyyaml):

    python3 deploy/public_site/build.py --domain c2o.live            # -> deploy/public_site/out
    python3 deploy/public_site/build.py --out /tmp/site --videos sim/workspace/videos
    python3 deploy/public_site/serve.py deploy/public_site/out        # look at it on :8085

Exit status 0 when the tree passed the audit, 2 when it did not (the tree is then removed).
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in (REPO / "tools" / "c2o_core" / "src", REPO / "tools" / "c2o_web" / "src", REPO / "sim" / "tools",
          REPO / "sim" / "packages" / "smo-common" / "src", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import strings as STR  # noqa: E402  (this folder)
from strings import CONTACT, CONTACT_NAME  # noqa: E402

LANGS = ("en", "fr")
e = html.escape

SMO_COMMON = REPO / "sim" / "packages" / "smo-common" / "src" / "smo_common"
DS_DIR = SMO_COMMON / "ui"
FR_TOOLS = SMO_COMMON / "ui" / "i18n" / "tools" / "fr.json"
DOWNLOADS = SMO_COMMON / "downloads.yaml"
SERIES = REPO / "books" / "series.yaml"
MISSIONS = REPO / "tools" / "missions"
C2O_WEB_STATIC = REPO / "tools" / "c2o_web" / "src" / "c2o_web" / "static"
PORTAL_PY = REPO / "sim" / "tools" / "portal.py"
MISSION_ID = "eosat1"

#: Reports beside the worked example that are internal working documents (owner, 2026-12-06).
INTERNAL_REPORTS = ("LEARNER_JOURNEY.md", "INDEPENDENT_CHECK.md", "CORRECTIONS_V3.md")

# ── the rules the audit enforces ─────────────────────────────────────────────
GNG_RE = re.compile(r"GNG\s*-?\s*1103", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SECRET_RES = (
    re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}"), re.compile(r"AKIA[0-9A-Z]{16}"), re.compile(r"\bya29\.[A-Za-z0-9_-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), re.compile(r"LIVEKIT_API_SECRET\s*="),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"), re.compile(r"SMO_LINK_SECRET\s*=\s*\S"),
)
PATH_RES = (re.compile(r"(?<![\w.])/(?:home|Users|root|opt/c2o|srv|var/lib/docker|tmp)/[\w.-]"),
            re.compile(r"\b[A-Z]:\\(?:Users|Windows)\\"))
SECRET_NAMES = re.compile(r"(^|/)(\.env(\..*)?|.*\.pem|.*\.key|credentials[^/]*\.json|session\.env|"
                          r"service[-_]account[^/]*\.json|id_(rsa|ed25519)[^/]*)$", re.I)
FORBIDDEN_SRC = (re.compile(r"(^|/)workspace/"), re.compile(r"(^|/)drafts?(/|$)"), re.compile(r"logbook"),
                 re.compile(r"_DRAFT"), re.compile(r"(^|/)\.git/"), re.compile(r"(^|/)node_modules/"))
#: The class registry (class lists, accounts, roles, timetable; docs/plan_2027-01/CLASS_REGISTRY.md §7):
#: no file whose path names it, and no text file that carries its marker, is ever published.
REGISTRY_NAME_RE = re.compile(r"registry|roster|class[_ -]?list|classlist|accounts\.json", re.I)
REGISTRY_MARK_RE = re.compile(r'"c2o_registry"\s*:')
#: EXPORT_CHECK_SPEC.md 4.1 MK-03 (document markings, first 20 lines) and MK-04 (anywhere).
MK03_RE = re.compile(r"\b(CONFIDENTIAL|authori[sz]ed use only|proprietary|company private|do not distribute|"
                     r"internal use only)\b", re.I)
MK04_RE = re.compile(r"\b(Distribution Statement [B-F]|NOFORN|FOUO|PROTECTED [ABC]|CLASSIFIED)\b|\bCUI\b")
MK01_RE = re.compile(r"\b(ITAR|22 CFR 120|USML)\b")
TEXT_EXT = {".html", ".css", ".js", ".json", ".txt", ".xml", ".svg", ".md", ".yaml", ".yml", ".csv", ".vtt"}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def human_size(n: int, lang: str) -> str:
    if n >= 1_000_000:
        v, u = n / 1_000_000, "MB" if lang == "en" else "Mo"
    else:
        v, u = max(1, round(n / 1000)), "kB" if lang == "en" else "ko"
    s = f"{v:.1f}" if isinstance(v, float) else str(v)
    if lang == "fr":
        s = s.replace(".", ",")
    return f"{s} {u}"


# ── catalogues ───────────────────────────────────────────────────────────────
class Text:
    """All the text sources, one ``t`` per language."""

    def __init__(self):
        self.fr_tools = json.loads(FR_TOOLS.read_text(encoding="utf-8"))
        from c2o_web import i18n as web_i18n
        self.web = web_i18n
        self.missing: list[str] = []

    def s(self, key: str, lang: str, **kw) -> str:
        """The site's own strings (strings.py)."""
        if key not in STR.S or lang not in STR.S[key]:
            self.missing.append(f"strings.py {key} [{lang}]")
            return key
        return STR.t(key, lang, **kw)

    def p(self, english: str, lang: str, context: str = "") -> str:
        """A string of the welcome page's catalogue (portal_catalog / portal.py), translated as the
        signed-in page translates it (sim/.../i18n/tools/fr.json)."""
        if lang == "en":
            return english
        key = f"{english}_{context}" if context else english
        v = self.fr_tools.get(key)
        if not v:
            self.missing.append(f"tools/fr.json {key!r}")
            return english
        return v

    def w(self, key: str, lang: str, **kw) -> str:
        """The tools host's catalogue (c2o_web i18n), for the worked-example labels."""
        cat = self.web.catalogue(lang)
        if key not in cat:
            if key not in self.web.catalogue("en"):
                self.missing.append(f"c2o_web i18n {key}")
                return key
            self.missing.append(f"c2o_web i18n {key} [{lang}]")
        return self.web.t(key, lang, **kw)

    def bi(self, d, lang: str, fallback: str = "") -> tuple[str, str]:
        """A {en, fr} value in the page language, else English: (text, its language)."""
        if isinstance(d, dict):
            if d.get(lang):
                return str(d[lang]), lang
            if d.get("en"):
                return str(d["en"]), "en"
        if isinstance(d, str):
            return d, "en"
        return fallback, "en"


def lang_attr(tl: str, lang: str) -> str:
    return "" if tl == lang else f' lang="{tl}"'


# ── the site being built ─────────────────────────────────────────────────────
@dataclass
class Source:
    dest: str           # path in the tree
    src: str            # repository-relative source, or "generated", or "videos:<rel>"
    kind: str           # page | asset | doc | book | example | video


@dataclass
class Site:
    out: Path
    domain: str
    robots: str = "index"
    commit: str = ""
    sources: list[Source] = field(default_factory=list)
    assets: dict[str, str] = field(default_factory=dict)       # logical name -> /assets/<hashed>
    pages: dict[str, set] = field(default_factory=dict)        # page path -> {langs}

    # URLs ---------------------------------------------------------------------
    @staticmethod
    def url(lang: str, path: str = "") -> str:
        path = path.lstrip("/")
        return ("/fr/" if lang == "fr" else "/") + path

    def app_url(self) -> str:
        return f"https://app.{self.domain}/"

    def tools_url(self, key: str = "") -> str:
        return f"https://tools.{self.domain}/{key}"

    def abs_url(self, lang: str, path: str = "") -> str:
        return f"https://{self.domain}{self.url(lang, path)}"

    # writing ------------------------------------------------------------------
    def _target(self, dest: str) -> Path:
        dest = dest.lstrip("/")
        p = (self.out / dest).resolve()
        if self.out.resolve() not in p.parents and p != self.out.resolve():
            raise ValueError(f"{dest} escapes the output folder")
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def write_bytes(self, dest: str, data: bytes, src: str, kind: str) -> str:
        self._target(dest).write_bytes(data)
        self.sources.append(Source(dest.lstrip("/"), src, kind))
        return "/" + dest.lstrip("/")

    def copy(self, dest: str, src: Path, kind: str, *, src_label: str | None = None) -> str:
        shutil.copyfile(src, self._target(dest))
        label = src_label or src.resolve().relative_to(REPO).as_posix()
        self.sources.append(Source(dest.lstrip("/"), label, kind))
        return "/" + dest.lstrip("/")

    def page(self, path: str, lang: str, text: str) -> None:
        path = path.strip("/")
        dest = ("fr/" if lang == "fr" else "") + (f"{path}/" if path else "") + "index.html"
        self.write_bytes(dest, text.encode("utf-8"), "generated", "page")
        self.pages.setdefault(path, set()).add(lang)

    def asset(self, name: str, data: bytes, src: str) -> str:
        stem, dot, ext = name.rpartition(".")
        hashed = f"assets/{stem}.{sha256_bytes(data)[:10]}.{ext}"
        url = self.write_bytes(hashed, data, src, "asset")
        self.assets[name] = url
        return url


# ── CSS: the welcome page's look plus the tools host's result styles ─────────
def _blocks(css: str) -> list[tuple[int, int, str]]:
    """Top-level blocks: (start, end, prelude)."""
    out, depth, start, i = [], 0, 0, 0
    pre_start = 0
    while i < len(css):
        c = css[i]
        if css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = len(css) if j < 0 else j + 2
            if depth == 0:
                pre_start = i
            continue
        if c == "{":
            if depth == 0:
                start = pre_start
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                out.append((start, i + 1, css[start:css.index("{", start)].strip()))
                pre_start = i + 1
        elif c == ";" and depth == 0:
            pre_start = i + 1
        i += 1
    return out


def _body(block: str) -> str:
    return block[block.index("{") + 1: block.rindex("}")]


def theme_css(css: str, *, dark_default: bool) -> tuple[str, str, str]:
    """Split a stylesheet's token blocks from its rules. Returns (light tokens, dark tokens, rest).
    ``dark_default``: the design system (dark :root, light [data-theme=light]); otherwise the
    tools host's sheets (light :root, dark in prefers-color-scheme)."""
    light = dark = ""
    keep = []
    last = 0
    for s, t, pre in _blocks(css):
        block = css[s:t]
        tokens = None
        if pre == ":root" and "--" in block:
            tokens = "dark" if dark_default else "light"
        elif pre == ':root[data-theme="light"]':
            tokens = "light"
        elif pre.replace(" ", "") == "@media(prefers-color-scheme:dark)":
            inner = _body(block).strip()
            if inner.startswith(":root"):
                tokens = "dark"
                block = inner
        if tokens:
            keep.append(css[last:s])
            last = t
            b = _body(block)
            if tokens == "light":
                light += b
            else:
                dark += b
    keep.append(css[last:])
    return light, dark, "".join(keep)


def build_css(site: Site, text: Text) -> str:
    ds = (DS_DIR / "design-system.css").read_text(encoding="utf-8")
    import tool_frame
    portal_css = _portal_page_css()
    app_css = (C2O_WEB_STATIC / "app.css").read_text(encoding="utf-8")
    viz_css = (C2O_WEB_STATIC / "viz" / "viz.css").read_text(encoding="utf-8")
    worked_css = (C2O_WEB_STATIC / "worked.css").read_text(encoding="utf-8")
    own = (HERE / "assets" / "site.css").read_text(encoding="utf-8")

    ds_light, ds_dark, ds_rest = theme_css(ds, dark_default=True)
    _al, _ad, app_rest = theme_css(app_css, dark_default=False)      # tokens come from the design system
    vz_light, vz_dark, vz_rest = theme_css(viz_css, dark_default=False)
    parts = [
        "/* C2O public site. Generated by deploy/public_site/build.py from: smo_common/ui/design-system.css "
        "(GPL-3.0), sim/tools/tool_frame.py and portal.py (GPL-3.0), tools/c2o_web static app.css, worked.css "
        "and viz/viz.css (MIT), and deploy/public_site/assets/site.css. Theme: :root[data-theme] set by "
        "theme.js; without JavaScript the system setting. */\n",
        # design system: dark by default, light on request or by system setting without JS
        f":root{{{ds_dark}}}\n:root[data-theme=\"light\"]{{{ds_light}}}\n"
        f"@media (prefers-color-scheme: light){{:root:not([data-theme]){{{ds_light}}}}}\n",
        ds_rest,
        # chart palette: light by default (as on the tools host), dark with the dark theme
        f":root{{{vz_light}}}\n:root[data-theme=\"dark\"]{{{vz_dark}}}\n"
        f"@media (prefers-color-scheme: dark){{:root:not([data-theme]){{{vz_dark}}}}}\n",
        "/* tools/c2o_web/static/app.css (tokens removed) */\n" + app_rest,
        "/* tools/c2o_web/static/viz/viz.css (palette moved above) */\n" + vz_rest,
        "/* tools/c2o_web/static/worked.css */\n" + worked_css,
        "/* sim/tools/tool_frame.py FRAME_CSS */\n" + tool_frame.FRAME_CSS,
        "/* sim/tools/portal.py PAGE_CSS */\n" + portal_css,
        "/* deploy/public_site/assets/site.css */\n" + own,
    ]
    css = "\n".join(parts)
    return css


def _portal_page_css() -> str:
    """portal.PAGE_CSS without importing portal.py (it needs aiohttp and a server)."""
    tree = ast.parse(PORTAL_PY.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PAGE_CSS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise RuntimeError("PAGE_CSS not found in sim/tools/portal.py")


def build_assets(site: Site, text: Text) -> None:
    for f in sorted((DS_DIR / "fonts").iterdir()):
        if f.suffix in (".woff2", ".txt"):
            site.copy(f"assets/fonts/{f.name}", f, "asset")
    site.asset("site.css", build_css(site, text).encode("utf-8"), "generated")
    site.asset("theme.js", (HERE / "assets" / "theme.js").read_bytes(), "deploy/public_site/assets/theme.js")
    site.asset("site.js", (HERE / "assets" / "site.js").read_bytes(), "deploy/public_site/assets/site.js")
    site.asset("viz.js", (C2O_WEB_STATIC / "viz" / "viz.js").read_bytes(), "tools/c2o_web/src/c2o_web/static/viz/viz.js")
    site.asset("viz-site.js", (HERE / "assets" / "viz-site.js").read_bytes(), "deploy/public_site/assets/viz-site.js")
    site.asset("favicon.svg", (HERE / "assets" / "favicon.svg").read_bytes(), "deploy/public_site/assets/favicon.svg")
    for lang in LANGS:
        cat = {k: v for k, v in text.web.catalogue(lang).items() if k.startswith("viz.")}
        en = {k: v for k, v in text.web.catalogue("en").items() if k.startswith("viz.")}
        cat = {**en, **cat}
        site.asset(f"viz-i18n-{lang}.json", json.dumps(cat, ensure_ascii=False, sort_keys=True).encode("utf-8"),
                   "tools/c2o_web/src/c2o_web/i18n")


# ── page frame ───────────────────────────────────────────────────────────────
NAV = (("", "nav.home"), ("tools/", "nav.tools"), ("example/", "nav.example"), ("docs/", "nav.docs"),
       ("books/", "nav.books"), ("access/", "nav.access"))


def sprite() -> str:
    from portal_icons import sprite as _sprite
    s = _sprite()
    # no inline style attributes (Content-Security-Policy style-src 'self'): site.css hides it
    return s.replace('style="position:absolute;width:0;height:0;overflow:hidden"', "")


def icon(name: str, cls: str = "pt-ic") -> str:
    from portal_icons import use
    return use(name, cls)


def frame(site: Site, text: Text, lang: str, path: str, title: str, body: str, *,
          section: str = "", crumbs: list[tuple[str, str | None]] | None = None,
          viz: bool = False, description: str = "") -> str:
    path = path.strip("/")
    path_slash = f"{path}/" if path else ""
    other = "fr" if lang == "en" else "en"
    nav = []
    for p, key in NAV:
        cur = ' aria-current="page"' if (p.rstrip("/") == path) else (
            ' aria-current="true"' if section and p.rstrip("/") == section and path != section else "")
        nav.append(f'<li><a href="{site.url(lang, p)}"{cur}>{e(text.s(key, lang))}</a></li>')
    crumbs_html = ""
    if crumbs:
        lis = []
        for label, href in crumbs:
            lis.append(f'<li><a href="{e(href)}">{e(label)}</a></li>' if href
                       else f'<li aria-current="page">{e(label)}</li>')
        crumbs_html = (f'<nav class="crumbs" aria-label="{e(text.s("nav.crumbs", lang))}"><ol>{"".join(lis)}</ol></nav>')
    robots = "index,follow" if site.robots == "index" else "noindex,nofollow"
    viz_tags = ""
    body_attr = f' data-lang="{lang}"'
    if viz:
        viz_tags = (f'<script src="{site.assets["viz.js"]}" defer></script>\n'
                    f'<script src="{site.assets["viz-site.js"]}" defer></script>\n')
        body_attr += f' data-viz-i18n="{site.assets[f"viz-i18n-{lang}.json"]}"'
    mail = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
    contact = text.s("contact.line", lang, name=e(CONTACT_NAME), mail=mail)
    commit = text.s("foot.built", lang, commit=e(site.commit)) if site.commit else ""
    desc = description or text.s("home.lead", lang)
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-default-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · C2O</title>
<meta name="description" content="{e(desc[:300])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{e(site.abs_url(lang, path_slash))}">
<link rel="alternate" hreflang="{lang}" href="{e(site.abs_url(lang, path_slash))}">
<link rel="alternate" hreflang="{other}" href="{e(site.abs_url(other, path_slash))}">
<link rel="icon" href="{site.assets['favicon.svg']}" type="image/svg+xml">
<link rel="stylesheet" href="{site.assets['site.css']}">
<script src="{site.assets['theme.js']}"></script>
<script src="{site.assets['site.js']}" defer></script>
{viz_tags}</head>
<body{body_attr}>
<a class="ds-skip" href="#main">{e(text.s("skip", lang))}</a>
{sprite()}
<header class="ps-bar">
<a class="ps-brand" href="{site.url(lang)}"><span class="tf-mark">C2O</span><span class="ps-brand-name">{e(text.p("from Concept to Orbit", lang))}</span></a>
<nav class="ps-nav" aria-label="{e(text.s("nav.label", lang))}"><ul>{"".join(nav)}</ul></nav>
<div class="ps-ctl">
<div class="ds-seg ps-theme" role="group" id="ps-theme" aria-label="{e(text.s("theme.label", lang))}" hidden>
<button type="button" data-theme-set="dark" aria-pressed="true">{e(text.s("theme.dark", lang))}</button>
<button type="button" data-theme-set="light" aria-pressed="false">{e(text.s("theme.light", lang))}</button>
</div>
<a class="ps-lang" href="{site.url(other, path_slash)}" hreflang="{other}" lang="{other}" aria-label="{e(text.s("nav.other_lang_label", lang))}">{e(text.s("nav.other_lang", lang))}</a>
<a class="ps-signin" href="{e(site.app_url())}" aria-label="{e(text.s("nav.signin_hint", lang))}">{icon("lock")}<span>{e(text.s("nav.signin", lang))}</span></a>
</div>
</header>
<main id="main" class="ps-main" tabindex="-1">
{crumbs_html}
{body}
</main>
<footer class="ps-foot">
<p>{e(text.s("foot.about", lang))}</p>
<p class="ps-contact">{contact}</p>
<p>{e(text.s("foot.privacy", lang))}</p>
{f"<p>{commit}</p>" if commit else ""}
</footer>
</body>
</html>
"""


def contact_box(site: Site, text: Text, lang: str, lead_key: str | None = None, extra: str = "") -> str:
    mail = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
    app = f'<a href="{e(site.app_url())}">app.{e(site.domain)}</a>'
    lead = f"<p>{e(text.s(lead_key, lang))}</p>" if lead_key else ""
    return (f'<aside class="ps-contact-box" aria-label="{e(text.s("nav.access", lang))}">'
            f'{icon("lock")}<div>{lead}'
            f'<p><strong>{text.s("contact.line", lang, name=e(CONTACT_NAME), mail=mail)}</strong></p>'
            f'<p>{text.s("contact.have_account", lang, app=app)}</p>{extra}</div></aside>')


# ── the catalogue of tools and screens ───────────────────────────────────────
@dataclass
class Entry:
    key: str
    stage: str
    name: str            # English (translated with Text.p)
    purpose: str         # English
    icon: str
    kind: str            # "tool" | "screen"


def entries() -> list[Entry]:
    import portal_catalog as pc
    out = []
    screens = _portal_services()
    for st in pc.STAGES:
        for key in STR.SCREEN_KEYS:
            s = screens[key]
            if s["section"] == st.key:
                out.append(Entry(key, st.key, s["name"], s["purpose"], pc.SERVICE_ICONS.get(key, "tools"), "screen"))
        for tool in pc.tools_for(st.key):
            out.append(Entry(tool.key, st.key, tool.name, tool.purpose, tool.icon, "tool"))
    return out


def _portal_services() -> dict[str, dict]:
    """portal.SERVICES read from its source (key, section, name, purpose)."""
    tree = ast.parse(PORTAL_PY.read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Service" and len(node.args) >= 4:
            def val(n):
                if isinstance(n, ast.Call):          # T("...")
                    n = n.args[0]
                return ast.literal_eval(n)
            key, section, name, purpose = (val(a) for a in node.args[:4])
            out[key] = {"section": section, "name": name, "purpose": purpose}
    return out


# ── the worked example ───────────────────────────────────────────────────────
class Example:
    """The mission package, checked, with every file it serves verified against the manifest."""

    def __init__(self, root: Path):
        from c2o_core import mission as mission_mod
        self.mod = mission_mod
        self.root = root
        m, problems = mission_mod.check(root)
        if problems or m is None:
            raise SystemExit(f"worked example {root.name}: {len(problems)} problems, first: {problems[:3]}")
        self.m = m
        self.verified: dict[str, str] = {}

    def read(self, rel: str) -> bytes:
        if rel not in self.m.manifest:
            raise FileNotFoundError(rel)
        p = self.root / rel
        if p.is_symlink() or not p.is_file():
            raise FileNotFoundError(rel)
        data = p.read_bytes()
        if sha256_bytes(data) != self.m.manifest[rel]:
            raise SystemExit(f"worked example: {rel} does not match the manifest")
        self.verified[rel] = self.m.manifest[rel]
        return data

    def publish(self, site: Site, rel: str) -> str:
        data = self.read(rel)
        return site.write_bytes(f"data/{self.m.id}/{rel}", data, f"tools/missions/{self.m.id}/{rel}", "example")

    def run_result(self, run, lang: str, text: Text) -> dict:
        from c2o_web import mdrender, runner
        for name in ("status.json", "web_result.json"):
            if f"{run.dir}/{name}" in self.m.manifest:
                self.read(f"{run.dir}/{name}")
        out = runner.read_run(self.root / run.dir)
        if "markdown" in out:
            md_name = next((f for f in out.get("files") or [] if f.endswith("_result.md")), None)
            if md_name:
                self.read(f"{run.dir}/out/{md_name}")
            # under the page's h3 "Result of ...": the report's own "#" becomes h4
            out["markdown_html"] = mdrender.render(out.pop("markdown"), shift=3, table_label=text.w("res.table", lang))
        if "NUMBERS.md" in (out.get("files") or []):
            self.read(f"{run.dir}/out/NUMBERS.md")
        files = [f for f in out.get("files") or [] if f"{run.dir}/out/{f}" in self.m.manifest]
        if run.show:
            files = [f for f in files if f in run.show] or files
        out["files"] = files
        out["figures"] = [f for f in out.get("figures") or [] if f in files]
        return out


def step_path(st) -> str:
    return f"example/{st.id}/"


def tool_title(text: Text, key: str, lang: str) -> tuple[str, str]:
    from c2o_web import chain
    if key in chain.TOOLS:
        ti = chain.TOOLS[key][1]
        return (ti.get(lang) or ti["en"]), (lang if ti.get(lang) else "en")
    if text.w(f"wx.tool.{key}", lang) != f"wx.tool.{key}":
        return text.w(f"wx.tool.{key}", lang), lang
    return key, "en"


def step_title(text: Text, st, lang: str) -> tuple[str, str]:
    if st.title:
        return text.bi(st.title, lang)
    return tool_title(text, st.tool, lang)


def outcome(kind: str, word: str) -> str:
    icons = {"pass": "✓", "fail": "✗", "error": "!", "busy": "…"}
    return (f'<span class="outcome {kind}"><span class="icon" aria-hidden="true">{icons.get(kind, "?")}</span>'
            f'<span>{e(word)}</span></span>')


def decision(text: Text, rec: dict | None, lang: str) -> str:
    if not rec:
        return e(text.w("wx.no_approval", lang))
    d = rec.get("decision", "")
    known = d in ("approved", "approved_with_changes", "rejected")
    return outcome("fail" if d == "rejected" else "pass",
                   text.w(f"wx.decision.{d}" if known else "wx.decision.unknown", lang))


def table(caption: str, head: list[str], rows: list[list[str]], cls: str = "", lang_of: str = "") -> str:
    th = "".join(f'<th scope="col">{e(h)}</th>' for h in head)
    body = []
    for r in rows:
        cells = [f'<th scope="row" data-label="{e(head[0])}">{r[0]}</th>']
        cells += [f'<td data-label="{e(head[i + 1])}">{c}</td>' for i, c in enumerate(r[1:])]
        body.append(f"<tr>{''.join(cells)}</tr>")
    return (f'<div class="table-wrap" role="region" tabindex="0" aria-label="{e(caption)}"{lang_of}>'
            f'<table class="{cls}"><caption>{e(caption)}</caption><thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def seed_list(site: Site, text: Text, ex: Example, st, lang: str, compact: bool = False) -> str:
    if not st.seeded_from:
        return f'<p class="note">{e(text.w("wx.seed_none", lang))}</p>'
    items = []
    for s in st.seeded_from:
        if s.get("step"):
            up = ex.m.step(s["step"])
            src = (f'<a href="{site.url(lang, step_path(up))}">{e(step_title(text, up, lang)[0])}</a>'
                   if up else e(s["step"]))
        else:
            src = e(text.w(f"wx.source.{s.get('source')}", lang))
        parts = [src]
        if s.get("output") is not None:
            parts.append(f'<code lang="en">{e(str(s["output"]))}</code>')
        if s.get("value") is not None:
            parts.append(f'= <span class="mono">{e(str(s["value"]))}{(" " + e(str(s["unit"]))) if s.get("unit") else ""}</span>')
        if s.get("into") and not compact:
            parts.append(f'{e(text.w("wx.seed_into", lang))} <code>{e(str(s["into"]))}</code>')
        items.append(f"<li>{' '.join(parts)}</li>")
    return f'<ul class="wx-seeds">{"".join(items)}</ul>'


def notes_dd(text: Text, st, lang: str) -> str:
    if not getattr(st, "notes", None):
        return ""
    t, tl = text.bi(st.notes, lang)
    return f'<dt>{e(text.w("wx.notes", lang))}</dt><dd class="wx-notes"{lang_attr(tl, lang)}>{e(t)}</dd>'


def actions_dd(text: Text, st, lang: str, compact: bool = False) -> str:
    acts = [a for a in ((st.approval or {}).get("actions") or []) if isinstance(a, dict)]
    if not acts:
        return ""
    if compact:
        items = ", ".join(f'<span class="mono">{e(str(a.get("id", "")))}</span> '
                          f'({e(text.w("wx.ap.due_short", lang, g=str(a.get("due", "–"))))})' for a in acts)
        return f'<dt>{e(text.w("wx.ap.actions", lang))}</dt><dd>{items}</dd>'
    lis = []
    for a in acts:
        txt = a.get("text")
        t, tl = text.bi(txt, lang) if isinstance(txt, dict) else (str(txt or ""), "en")
        meta = text.w("wx.ap.owner_due", lang, owner=str(a.get("owner", "")), g=str(a.get("due", "–")))
        if a.get("assigned"):
            meta += " · " + text.w("wx.ap.assigned", lang)
        if a.get("merges"):
            meta += " · " + text.w("wx.ap.merges", lang, ids=", ".join(str(x) for x in a["merges"]))
        lis.append(f'<li id="act-{e(str(a.get("id", "")))}"><span class="mono">{e(str(a.get("id", "")))}</span> '
                   f'<span{lang_attr(tl, lang)}>{e(t)}</span> <span class="note">({e(meta)})</span></li>')
    return f'<dt>{e(text.w("wx.ap.actions", lang))}</dt><dd><ul class="wx-acts">{"".join(lis)}</ul></dd>'


def approval_block(text: Text, st, lang: str) -> str:
    rec = st.approval
    if not rec:
        return f'<p>{e(text.w("wx.no_approval", lang))}</p>'
    rows = [(text.w("wx.ap.decision", lang), decision(text, rec, lang)),
            (text.w("wx.ap.id", lang), f'<code>{e(str(rec.get("id", "")))}</code>')]
    for k in ("ci", "baseline", "version", "phase", "element"):
        if rec.get(k) is not None:
            rows.append((text.w(f"wx.ap.{k}", lang), e(str(rec[k]))))
    # roles and seats only: a person's name never reaches the public site (audit checks it too)
    by = "".join(f'<li>{e(" · ".join(str(d[k]) for k in ("seat", "role") if d.get(k)))} · '
                 f'<time>{e(str(d.get("at", "")))}</time></li>' for d in rec.get("decided_by") or [])
    rows.append((text.w("wx.ap.decided_by", lang), f'<ul lang="en">{by}</ul>'))
    rows.append((text.w("wx.ap.rationale", lang), f'<span lang="en">{e(str(rec.get("rationale", "")))}</span>'))
    if rec.get("changes"):
        ch = "".join(f'<li><code>{e(str(c.get("key")))}</code>: {e(str(c.get("proposed")))} → {e(str(c.get("approved")))}</li>'
                     for c in rec["changes"] if isinstance(c, dict))
        rows.append((text.w("wx.ap.changes", lang), f"<ul>{ch}</ul>"))
    if rec.get("evidence"):
        ev = "".join(f'<li class="mono">{e(", ".join(f"{k} {v}" for k, v in x.items()))}</li>'
                     for x in rec["evidence"] if isinstance(x, dict))
        rows.append((text.w("wx.ap.evidence", lang), f"<ul>{ev}</ul>"))
    rows.append((text.w("wx.ap.content", lang), f'<code>{e(str(rec.get("content_sha", ""))[:16])}…</code> '
                 + outcome("pass", text.w("wx.ap.content_ok", lang))))
    return ('<dl class="wx-dl">' + "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>" for k, v in rows)
            + actions_dd(text, st, lang) + notes_dd(text, st, lang) + "</dl>")


def viz_box(viz: dict) -> str:
    if viz.get("panels") or viz.get("verdicts"):
        return f'<div class="wx-viz-run" data-viz-run="{e(json.dumps(viz, ensure_ascii=False))}"></div>'
    return ""


def result_block(site: Site, text: Text, ex: Example, run, res: dict, lang: str, hid: str) -> str:
    st = res.get("status") or {}
    run_lang = st.get("lang") or "en"
    lang_of = lang_attr(run_lang, lang)
    checks = res.get("checks") or []
    failed = [c for c in checks if not c.get("passed")]
    if res.get("error"):
        kind, word = "error", text.w("run.failed", lang)
    elif res.get("passed") is False or failed or res.get("exit_code") == 1:
        kind, word = "fail", text.w("run.not_passed", lang)
    else:
        kind, word = "pass", text.w("run.passed", lang)
    parts = [f'<div class="summary-box {kind}"><p>{outcome(kind, word)}</p>']
    if checks:
        parts.append(f'<p>{e(text.w("wx.checks_count", lang, n=len(checks) - len(failed), total=len(checks)))}</p>')
    if res.get("error"):
        parts.append(f'<p lang="en">{e(str(res["error"]))}</p>')
    parts.append(f'<p class="note">{e(text.w("wx.run_id", lang, id=run.id))}'
                 + (f' · {e(text.w("wx.run_lang", lang, language=run_lang))}' if st.get("lang") else "") + "</p></div>")
    viz = res.get("viz") or {}
    vb = viz_box(viz)
    if vb:
        parts.append(vb + f'<noscript><p class="note">{e(text.s("ex.charts_js", lang))}</p></noscript>')
    if checks:
        rows = [[e(str(c.get("name", ""))),
                 outcome("pass" if c.get("passed") else "fail", text.w("res.pass" if c.get("passed") else "res.fail", lang)),
                 e(str(c.get("detail", "")))] for c in checks]
        parts.append(table(text.w("res.checks", lang), [text.w("res.check", lang), text.w("res.result", lang),
                                                       text.w("res.detail", lang)], rows, lang_of=lang_of))
    nums = res.get("numbers") or {}
    if nums.get("rows"):
        head = nums["head"]
        rows = [[e(r[0])] + [f'<span class="mono">{e(c)}</span>' for c in r[1:len(head)]] for r in nums["rows"]]
        parts.append(table(text.w("res.numbers", lang), head, rows, lang_of=lang_of))
    for f in res.get("figures") or []:
        url = ex.publish(site, f"{run.dir}/out/{f}")
        parts.append(f'<figure class="png"><img src="{e(url)}" alt="{e(text.w("res.figure_alt", lang, name=f))}" '
                     f'loading="lazy"><figcaption class="mono">{e(f)}</figcaption></figure>')
    if res.get("markdown_html"):
        md = res["markdown_html"]
        parts.append(f'<details><summary>{e(text.w("res.full", lang))}</summary>'
                     f'<div class="result-md" lang="{e(run_lang)}">{md}</div></details>')
    others = [f for f in res.get("files") or [] if f not in (res.get("figures") or [])]
    if others:
        lis = []
        for f in others:
            url = ex.publish(site, f"{run.dir}/out/{f}")
            lis.append(f'<li><a class="mono" href="{e(url)}" download>{e(f)}</a></li>')
        parts.append(f'<h4 id="{hid}-files">{e(text.w("res.files", lang))}</h4><ul>{"".join(lis)}</ul>')
    return "".join(parts)


def page_example(site: Site, text: Text, ex: Example, lang: str) -> None:
    m = ex.m
    title, tl = text.bi(m.title, lang, m.id)
    desc, dl = text.bi(m.description, lang)
    meta = [f'<dt>{e(text.w("wx.version", lang))}</dt><dd>{m.version}</dd>']
    if m.spacecraft:
        meta.append(f'<dt>{e(text.w("wx.spacecraft", lang))}</dt><dd>{e(m.spacecraft)}</dd>')
    if m.built:
        meta.append(f'<dt>{e(text.w("wx.built", lang))}</dt><dd>{e(str(m.built))}</dd>')
    meta.append(f'<dt>{e(text.s("ex.steps_count", lang))}</dt><dd>{len(m.thread)}</dd>')
    steps = []
    for i, st in enumerate(m.thread, 1):
        stt, stl = step_title(text, st, lang)
        tt, ttl = tool_title(text, st.tool, lang)
        down = [m.step(d) for d in m.downstream(st.id)]
        feeds = (", ".join(f'<a href="{site.url(lang, step_path(d))}">{e(step_title(text, d, lang)[0])}</a>' for d in down)
                 if down else e(text.w("wx.feeds_none", lang)))
        tags = []
        if st.stage:
            tags.append(e(_chain_stage_title(st.stage, lang)))
        if st.phase:
            tags.append(e(text.w("wx.phase_n", lang, n=st.phase)))
        guide = (f' · <a href="{site.url(lang, f"tools/{st.tool}/")}">{e(text.s("ex.tool_guide", lang))}'
                 f'<span class="visually-hidden"> {e(tt)}</span></a>') if st.tool in _guide_keys() else ""
        steps.append(
            f'<li class="wx-step" id="s-{e(st.id)}"><div class="wx-step-head"><span class="wx-n" aria-hidden="true">{i}</span>'
            f'<h3><span class="visually-hidden">{e(text.w("wx.step_n", lang, n=i))} </span>'
            f'<a href="{site.url(lang, step_path(st))}"{lang_attr(stl, lang)}>{e(stt)}</a></h3>'
            f'<p class="wx-tags"><span{lang_attr(ttl, lang)}>{e(tt)}</span>'
            + (" · " + " · ".join(tags) if tags else "") + "</p></div>"
            f'<dl class="wx-dl"><dt>{e(text.w("wx.seeded_from", lang))}</dt><dd>{seed_list(site, text, ex, st, lang, compact=True)}</dd>'
            f'<dt>{e(text.w("wx.feeds", lang))}</dt><dd>{feeds}</dd>'
            f'<dt>{e(text.w("wx.approval", lang))}</dt><dd>{decision(text, st.approval, lang)}'
            + (f' <code>{e(str(st.approval.get("id", "")))}</code>' if st.approval else "") + "</dd>"
            f'<dt>{e(text.w("wx.cases", lang))}</dt><dd>' + ", ".join(f'<code>{e(PurePosixPath(c).name)}</code>' for c in st.cases)
            + "</dd>" + notes_dd(text, st, lang) + actions_dd(text, st, lang, compact=True)
            + f'</dl><p class="wx-links"><a href="{site.url(lang, step_path(st))}">{e(text.s("ex.open_step", lang))}'
            f'<span class="visually-hidden"> {e(stt)}</span></a>{guide}</p></li>')
    body = (f'<h1{lang_attr(tl, lang)}>{e(title)}</h1><p class="lead"{lang_attr(dl, lang)}>{e(desc)}</p>'
            f'<dl class="stats">{"".join(meta)}</dl>'
            f'<p>{e(text.w("wx.mission_help", lang))}</p>'
            + contact_box(site, text, lang, "ex.lead_ro")
            + f'<p class="note">{e(text.s("ex.verified", lang))} {e(text.s("ex.licence", lang))}</p>'
            + phase_rail(site, text, ex, lang)
            + f'<section aria-labelledby="h-thread"><h2 id="h-thread">{e(text.w("wx.thread", lang))}</h2>'
            + f'<p>{e(text.w("wx.thread_help", lang))}</p><ol class="wx-thread">{"".join(steps)}</ol></section>')
    site.page("example", lang, frame(site, text, lang, "example", title, body,
                                     crumbs=[(text.s("nav.home", lang), site.url(lang)), (title, None)],
                                     description=desc))


def _chain_stage_title(key: str, lang: str) -> str:
    from c2o_web import chain
    for s in chain.STAGES:
        if s[0] == key:
            return s[1][lang]
    return key


_GUIDE_KEYS: set[str] = set()


def _guide_keys() -> set[str]:
    return _GUIDE_KEYS


def phase_rail(site: Site, text: Text, ex: Example, lang: str) -> str:
    m = ex.m
    phases = ("0", "A", "B", "C", "D", "E", "F")
    lis = []
    for ph in phases:
        steps = [s for s in m.thread if s.phase == ph]
        name = text.w(f"wx.phase.{ph}", lang)
        if steps:
            chips = "".join(f'<li><a href="#s-{e(s.id)}">{e(step_title(text, s, lang)[0])}</a></li>' for s in steps)
            lis.append(f'<li class="wx-phase has"><span class="wx-ph">{e(ph)}</span> <span class="wx-ph-name">{e(name)}</span>'
                       f'<ul>{chips}</ul></li>')
        else:
            lis.append(f'<li class="wx-phase"><span class="wx-ph">{e(ph)}</span> <span class="wx-ph-name">{e(name)}</span>'
                       f'<p class="note">{e(text.w("wx.phase_empty", lang))}</p></li>')
    return (f'<section aria-labelledby="h-phases"><h2 id="h-phases">{e(text.w("wx.phases", lang))}</h2>'
            f'<ol class="wx-rail">{"".join(lis)}</ol></section>')


def page_step(site: Site, text: Text, ex: Example, st, lang: str, results: dict) -> None:
    m = ex.m
    idx = m.thread.index(st) + 1
    stt, stl = step_title(text, st, lang)
    tt, ttl = tool_title(text, st.tool, lang)
    ex_title, _ = text.bi(m.title, lang, m.id)
    down = [m.step(d) for d in m.downstream(st.id)]
    parts = [f'<h1><span class="ps-kicker">{e(text.w("wx.step_n", lang, n=idx).rstrip("."))}</span> '
             f'<span{lang_attr(stl, lang)}>{e(stt)}</span></h1>']
    tags = [f'<span{lang_attr(ttl, lang)}>{e(tt)}</span>']
    if st.stage:
        tags.append(e(_chain_stage_title(st.stage, lang)))
    if st.phase:
        tags.append(e(text.w("wx.phase_n", lang, n=st.phase)))
    parts.append(f'<p class="wx-tags">{" · ".join(tags)}</p>')
    if st.tool in _guide_keys():
        parts.append(f'<p><a href="{site.url(lang, f"tools/{st.tool}/")}">{e(text.s("ex.tool_guide", lang))}{"\u00a0:" if lang == "fr" else ":"} '
                     f'<span{lang_attr(ttl, lang)}>{e(tt)}</span></a></p>')
    parts.append(f'<p class="note">{e(text.w("wx.read_only_help", lang).split(".")[0])}.</p>')
    # the cases are long: a short list of the sections, so the results are one step away
    parts.append(f'<nav class="ps-jump" aria-label="{e(text.s("ex.on_page", lang))}"><ul>'
                 f'<li><a href="#h-where">{e(text.w("wx.where_thread", lang))}</a></li>'
                 f'<li><a href="#h-cases">{e(text.w("wx.cases", lang))}</a></li>'
                 f'<li><a href="#h-appr">{e(text.w("wx.approval", lang))}</a></li>'
                 f'<li><a href="#h-res">{e(text.w("wx.results", lang))}</a></li></ul></nav>')
    parts.append(f'<section aria-labelledby="h-where"><h2 id="h-where">{e(text.w("wx.where_thread", lang))}</h2><dl class="wx-dl">'
                 f'<dt>{e(text.w("wx.seeded_from", lang))}</dt><dd>{seed_list(site, text, ex, st, lang)}</dd>'
                 f'<dt>{e(text.w("wx.feeds", lang))}</dt><dd>'
                 + (", ".join(f'<a href="{site.url(lang, step_path(d))}">{e(step_title(text, d, lang)[0])}</a>' for d in down)
                    if down else e(text.w("wx.feeds_none", lang)))
                 + f'</dd></dl><p><a href="{site.url(lang, "example/")}#s-{e(st.id)}">{e(text.w("wx.see_thread", lang))}</a></p></section>')
    parts.append(f'<section aria-labelledby="h-cases"><h2 id="h-cases">{e(text.w("wx.cases", lang))}</h2>')
    for c in st.cases:
        name = PurePosixPath(c).name
        data = ex.read(c)
        url = ex.publish(site, c)
        try:
            txt = data.decode("utf-8")
        except UnicodeDecodeError:
            txt = None
        parts.append(f'<h3 class="mono">{e(name)}</h3>')
        if txt is not None:
            parts.append(f'<pre class="code wx-yaml" tabindex="0" lang="en" aria-label="{e(text.w("wx.case_text", lang, name=name))}">{e(txt)}</pre>')
        parts.append(f'<p><a class="button" href="{e(url)}" download="{e(name)}">'
                     f'{e(text.s("ex.download_case", lang, name=name))}</a></p>')
    parts.append("</section>")
    parts.append(f'<section aria-labelledby="h-appr"><h2 id="h-appr">{e(text.w("wx.approval", lang))}</h2>'
                 f'{approval_block(text, st, lang)}</section>')
    parts.append(f'<section aria-labelledby="h-res"><h2 id="h-res">{e(text.w("wx.results", lang))}</h2>')
    if not st.runs:
        parts.append(f'<p>{e(text.w("wx.no_runs", lang))}</p>')
    has_viz = False
    for k, run in enumerate(st.runs):
        res = results[(st.id, run.id, lang)]
        hid = f"r{k}"
        parts.append(f'<h3 id="{hid}">{e(text.w("wx.result_of", lang, name=PurePosixPath(run.case).name))}</h3>')
        parts.append(f'<div class="ps-run" aria-labelledby="{hid}">' + result_block(site, text, ex, run, res, lang, hid) + "</div>")
        has_viz = has_viz or bool(viz_box(res.get("viz") or {}))
    parts.append("</section>")
    # previous / next
    prev_st = m.thread[idx - 2] if idx > 1 else None
    next_st = m.thread[idx] if idx < len(m.thread) else None
    pn = []
    if prev_st:
        pn.append(f'<a rel="prev" href="{site.url(lang, step_path(prev_st))}"><span class="note">{e(text.s("ex.prev", lang))}</span> '
                  f'{e(step_title(text, prev_st, lang)[0])}</a>')
    if next_st:
        pn.append(f'<a rel="next" href="{site.url(lang, step_path(next_st))}"><span class="note">{e(text.s("ex.next", lang))}</span> '
                  f'{e(step_title(text, next_st, lang)[0])}</a>')
    parts.append(f'<nav class="ps-prevnext" aria-label="{e(text.s("ex.thread_link", lang))}">{"".join(pn)}</nav>')
    parts.append(contact_box(site, text, lang, "ex.lead_ro"))
    body = "\n".join(parts)
    site.page(step_path(st), lang, frame(
        site, text, lang, step_path(st), f"{text.w('wx.step_n', lang, n=idx)} {stt}", body, section="example",
        crumbs=[(text.s("nav.home", lang), site.url(lang)), (ex_title, site.url(lang, "example/")),
                (text.w("wx.step_n", lang, n=idx).rstrip("."), None)],
        viz=has_viz, description=f"{ex_title}: {stt}"))


# ── tool guide ───────────────────────────────────────────────────────────────
def page_tools_index(site: Site, text: Text, ents: list[Entry], ex: Example, lang: str) -> None:
    import portal_catalog as pc
    secs = []
    for n, st in enumerate(pc.STAGES, 1):
        items = [en for en in ents if en.stage == st.key]
        lis = "".join(_tile(site, text, en, ex, lang) for en in items)
        secs.append(f'<li class="pt-stage st-{st.key}" id="stage-{st.key}"><section aria-labelledby="h-{st.key}">'
                    f'<span class="pt-node" aria-hidden="true">{icon(st.icon)}</span>'
                    f'<header class="pt-stage-h"><span class="pt-stage-n" aria-hidden="true">{n:02d}</span>'
                    f'<h2 id="h-{st.key}">{e(text.p(st.title, lang, "stage"))}</h2>'
                    f'<p class="pt-stage-sub">{e(text.p(st.sub, lang))}</p></header>'
                    f'<p class="pt-goal">{e(text.p(st.goal, lang))}</p><ul class="pt-grid">{lis}</ul></section></li>')
    body = (f'<h1>{e(text.s("tools.title", lang))}</h1><p class="lead">{e(text.s("tools.lead", lang))}</p>'
            + contact_box(site, text, lang)
            + f'<ol class="pt-stages ps-stages">{"".join(secs)}</ol>')
    site.page("tools", lang, frame(site, text, lang, "tools", text.s("tools.title", lang), body,
                                   crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("tools.title", lang), None)],
                                   description=text.s("tools.lead", lang)))


def _tile(site: Site, text: Text, en: Entry, ex: Example, lang: str) -> str:
    in_ex = bool(ex.m.steps_for(en.key)) or (en.key == "design" and bool(ex.m.steps_for("spacecdf")))
    tags = [f'<span class="pt-tag">{icon("lock")}<span>{e(text.s("tag.account", lang))}</span></span>']
    if in_ex:
        tags.append(f'<span class="pt-tag">{icon("review")}<span>{e(text.s("tag.example", lang))}</span></span>')
    return (f'<li><a class="pt-tile" id="tile-{e(en.key)}" href="{site.url(lang, f"tools/{en.key}/")}">'
            f'<span class="pt-tile-ic">{icon(en.icon)}</span>'
            f'<span class="pt-tile-tx"><span class="pt-name">{e(text.p(en.name, lang))}</span>'
            f'<span class="pt-purpose">{e(text.p(en.purpose, lang))}</span>{"".join(tags)}</span>'
            f'<span class="pt-go">{icon("arrow")}</span></a></li>')


def _lifecycle_strip(site: Site, text: Text, stage: str, lang: str) -> str:
    import portal_catalog as pc
    steps = []
    for n, st in enumerate(pc.STAGES, 1):
        cur = ' aria-current="step"' if st.key == stage else ""
        steps.append(f'<li><a class="step st-{st.key}"{cur} href="{site.url(lang, "tools/")}#stage-{st.key}">'
                     f'<span class="n" aria-hidden="true">{n}</span>{e(text.p(st.title, lang, "stage"))}</a></li>')
    return f'<ol class="lifecycle" aria-label="{e(text.p("Mission lifecycle", lang))}">{"".join(steps)}</ol>'


def page_tool(site: Site, text: Text, en: Entry, ents: list[Entry], ex: Example, lang: str,
              results: dict) -> bool:
    import portal_catalog as pc
    from c2o_web import chain
    stage = next(s for s in pc.STAGES if s.key == en.stage)
    n_stage = [s.key for s in pc.STAGES].index(en.stage) + 1
    name = text.p(en.name, lang)
    keys = {x.key for x in ents}
    parts = [f'<h1>{e(name)}</h1>',
             f'<p class="lead">{e(text.p(en.purpose, lang))}</p>',
             f'<dl class="stats"><dt>{e(text.s("tool.kind", lang))}</dt><dd>'
             f'{e(text.s("tool.engineering" if en.kind == "tool" else "tool.screen", lang))}'
             + (f' · <code>c2o-{e(en.key)}</code>' if en.kind == "tool" else "") + "</dd></dl>"]
    # what it does
    does = []
    if en.key in chain.TOOLS:
        line, ll = text.bi(chain.TOOLS[en.key][2], lang)
        does.append(f'<p{lang_attr(ll, lang)}>{e(line)}</p>')
    get_key = f"viz.get.{en.key}"
    gets = []
    if get_key in text.web.catalogue("en"):
        gets = [s.strip() for s in text.w(get_key, lang).split("|") if s.strip()]
    parts.append(f'<section aria-labelledby="h-does"><h2 id="h-does">{e(text.s("tool.does", lang))}</h2>'
                 + ("".join(does) or f'<p>{e(text.p(en.purpose, lang))}</p>') + "</section>")
    # where it sits
    fed = [k for k, v in chain.TOOLS.items() if en.key in v[3]]
    feeds = list(chain.TOOLS[en.key][3]) if en.key in chain.TOOLS else []

    def links(ks):
        out = []
        for k in ks:
            label = next((text.p(x.name, lang) for x in ents if x.key == k), tool_title(text, k, lang)[0])
            out.append(f'<li><a href="{site.url(lang, f"tools/{k}/")}">{e(label)}</a></li>' if k in keys
                       else f"<li>{e(label)}</li>")
        return f'<ul>{"".join(out)}</ul>' if out else f'<p class="note">{e(text.s("tool.none", lang))}</p>'
    parts.append(f'<section aria-labelledby="h-where"><h2 id="h-where">{e(text.s("tool.where", lang))}</h2>'
                 f'<p>{e(text.s("tool.stage", lang, n=n_stage, stage=text.p(stage.title, lang, "stage")))}. '
                 f'{e(text.p(stage.goal, lang))}</p>'
                 f'<div class="tool-where">{_lifecycle_strip(site, text, en.stage, lang)}</div></section>')
    # needs / produces
    steps = ex.m.steps_for(en.key) or (ex.m.steps_for("spacecdf") if en.key == "design" else [])
    needs = [f'<h3>{e(text.s("tool.fed_by", lang))}</h3>' + links(fed)] if en.kind == "tool" else []
    if en.kind == "screen":
        needs.append(f'<p>{e(text.s("tool.screen_needs", lang))}</p>')
    if steps and steps[0].seeded_from:
        needs.append(f'<p>{e(text.s("tool.case_inputs", lang))}</p>' + seed_list(site, text, ex, steps[0], lang))
    parts.append(f'<section aria-labelledby="h-needs"><h2 id="h-needs">{e(text.s("tool.needs", lang))}</h2>{"".join(needs)}</section>')
    prod = []
    if gets:
        prod.append(f'<ul>{"".join(f"<li>{e(g)}</li>" for g in gets)}</ul>')
    if en.kind == "tool":
        prod.append(f'<h3>{e(text.s("tool.feeds", lang))}</h3>' + links(feeds))
    if prod:
        parts.append(f'<section aria-labelledby="h-prod"><h2 id="h-prod">{e(text.s("tool.produces", lang))}</h2>{"".join(prod)}</section>')
    # in the worked example
    has_viz = False
    if steps:
        lis = []
        for st in steps:
            i = ex.m.thread.index(st) + 1
            stt, stl = step_title(text, st, lang)
            lis.append(f'<li><a href="{site.url(lang, step_path(st))}">'
                       f'{e(text.s("tool.step_link", lang, n=i, title=stt))}</a> · {decision(text, st.approval, lang)}</li>')
        parts.append(f'<section aria-labelledby="h-ex"><h2 id="h-ex">{e(text.s("tool.in_example", lang))}</h2>'
                     f'<ul class="ps-steps">{"".join(lis)}</ul>')
        st = steps[0]
        if st.runs:
            run = st.runs[0]
            res = results[(st.id, run.id, lang)]
            viz = viz_box(res.get("viz") or {})
            figs = res.get("figures") or []
            if viz or figs:
                has_viz = bool(viz)
                i = ex.m.thread.index(st) + 1
                pics = [viz] if viz else []
                for f in figs:
                    url = ex.publish(site, f"{run.dir}/out/{f}")
                    pics.append(f'<figure class="png"><img src="{e(url)}" alt="{e(text.w("res.figure_alt", lang, name=f))}" '
                                f'loading="lazy"><figcaption class="mono">{e(f)}</figcaption></figure>')
                parts.append(f'<h3 id="h-pics">{e(text.s("tool.pictures", lang))}</h3>'
                             f'<p class="note">{e(text.s("tool.pictures_note", lang, n=i))}</p>'
                             f'<div class="ps-run" aria-labelledby="h-pics">{"".join(pics)}</div>'
                             + (f'<noscript><p class="note">{e(text.s("ex.charts_js", lang))}</p></noscript>' if viz else ""))
        parts.append("</section>")
    else:
        parts.append(f'<section aria-labelledby="h-ex"><h2 id="h-ex">{e(text.s("tool.in_example", lang))}</h2>'
                     f'<p>{e(text.s("tool.not_in_example", lang))}</p></section>')
    # run it
    target = site.tools_url(en.key) if en.kind == "tool" else f"https://{en.key}.{site.domain}/"
    extra = f'<p>{e(text.s("tool.open_signed_in", lang, name=name).split(name)[0])}<a href="{e(target)}">{e(name)}</a>' \
            f'{e(text.s("tool.open_signed_in", lang, name=name).split(name)[1])}</p>'
    parts.append(f'<section aria-labelledby="h-run"><h2 id="h-run">{e(text.s("tool.run_h", lang))}</h2>'
                 + contact_box(site, text, lang, "tool.run_needs", extra) + "</section>")
    site.page(f"tools/{en.key}", lang, frame(
        site, text, lang, f"tools/{en.key}", name, "\n".join(parts), section="tools",
        crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("tools.title", lang), site.url(lang, "tools/")),
                (name, None)], viz=has_viz, description=text.p(en.purpose, lang)))
    return has_viz


# ── home ─────────────────────────────────────────────────────────────────────
def page_home(site: Site, text: Text, ents: list[Entry], ex: Example, lang: str) -> None:
    import portal_catalog as pc
    from portal_icons import hero_picture
    flow = []
    for n, st in enumerate(pc.STAGES, 1):
        sep = ('<svg class="pt-sep" aria-hidden="true" focusable="false" viewBox="0 0 28 16"><path d="M2 8h22M19 3l5 5-5 5"/></svg>'
               if n < len(pc.STAGES) else "")
        flow.append(f'<li class="st-{st.key}"><a href="#stage-{st.key}"><span class="pt-flow-n" aria-hidden="true">{n}</span>'
                    f'{icon(st.icon)}<span>{e(text.p(st.title, lang, "stage"))}</span></a>{sep}</li>')
    stages = []
    for n, st in enumerate(pc.STAGES, 1):
        items = [en for en in ents if en.stage == st.key]
        stages.append(
            f'<li class="pt-stage st-{st.key}" id="stage-{st.key}"><section aria-labelledby="h-{st.key}">'
            f'<span class="pt-node" aria-hidden="true">{icon(st.icon)}</span>'
            f'<header class="pt-stage-h"><span class="pt-stage-n" aria-hidden="true">{n:02d}</span>'
            f'<h3 id="h-{st.key}">{e(text.p(st.title, lang, "stage"))}</h3>'
            f'<p class="pt-stage-sub">{e(text.p(st.sub, lang))}</p></header>'
            f'<p class="pt-goal">{e(text.p(st.goal, lang))}</p>'
            f'<ul class="pt-grid">{"".join(_tile(site, text, en, ex, lang) for en in items)}</ul>'
            f'<p class="pt-handoff">{icon("arrow" if n < len(pc.STAGES) else "loopback")}<span>{e(text.p(st.handoff, lang))}</span></p>'
            '</section></li>')
    mail = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
    app = f'<a href="{e(site.app_url())}">app.{e(site.domain)}</a>'
    hero = (
        '<section class="pt-hero" aria-labelledby="h-hero"><div class="pt-hero-text">'
        f'<p class="pt-eyebrow"><span class="pt-c2o">C2O</span><span>{e(text.p("from Concept to Orbit", lang))}</span></p>'
        f'<h1 class="pt-hero-h" id="h-hero">{e(text.p("Take a CubeSat mission from concept to orbit", lang))}</h1>'
        f'<p class="pt-hero-p">{e(text.s("home.lead", lang))}</p>'
        '<ul class="pt-actions">'
        f'<li><a class="pt-act is-primary" href="{site.url(lang, "example/")}">{icon("review")}<span>{e(text.s("home.cta_example", lang))}</span></a></li>'
        f'<li><a class="pt-act" href="{site.url(lang, "tools/")}">{icon("tools")}<span>{e(text.s("home.cta_tools", lang))}</span></a></li>'
        f'<li><a class="pt-act" href="{site.url(lang, "docs/")}">{icon("book")}<span>{e(text.s("nav.docs", lang))}</span></a></li>'
        '</ul></div>'
        f'<div class="pt-hero-art">{hero_picture(tuple(s.key for s in pc.STAGES))}</div></section>')
    open_items = "".join(f"<li>{e(text.s(f'home.open_{i}', lang))}</li>" for i in range(1, 5))
    acct_items = "".join(f"<li>{e(text.s(f'home.account_{i}', lang))}</li>" for i in range(1, 4))
    access = (
        '<section class="ps-access" aria-labelledby="h-open">'
        f'<div class="ps-col"><h2 id="h-open">{e(text.s("home.open_h", lang))}</h2><ul>{open_items}</ul></div>'
        f'<div class="ps-col ps-col-lock"><h2 id="h-acct">{icon("lock")}<span>{e(text.s("home.account_h", lang))}</span></h2>'
        f'<ul>{acct_items}</ul>'
        f'<p><strong>{text.s("contact.line", lang, name=e(CONTACT_NAME), mail=mail)}</strong></p>'
        f'<p>{text.s("contact.have_account", lang, app=app)}</p></div></section>')
    body = (hero + access
            + '<nav class="pt-flow-wrap" aria-labelledby="h-flow">'
            f'<h2 class="pt-sec-h" id="h-flow">{e(text.p("Mission lifecycle", lang))}</h2>'
            f'<p class="pt-sec-sub">{e(text.s("home.lifecycle_lead", lang))}</p>'
            f'<ol class="pt-flow">{"".join(flow)}</ol>'
            f'<p class="pt-loop">{icon("loopback")}<span>{e(text.p("Review feeds the next mission concept, and the cycle starts again.", lang))}</span></p>'
            '</nav>'
            f'<ol class="pt-stages" aria-labelledby="h-flow">{"".join(stages)}</ol>')
    site.page("", lang, frame(site, text, lang, "", text.s("home.title", lang), body))


# ── documentation, videos, books, access, 404 ────────────────────────────────
def load_downloads() -> dict:
    from smo_common import downloads
    return downloads.load_manifest(DOWNLOADS)


def pdf_text(p: Path) -> str | None:
    exe = shutil.which("pdftotext")
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-q", "-enc", "UTF-8", str(p), "-"], capture_output=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.decode("utf-8", "replace")


def text_problems(txt: str, where: str, *, contact_ok: bool = True) -> list[str]:
    """The content rules shared by pages, data files and PDF text."""
    probs = []
    if GNG_RE.search(txt):
        probs.append(f"{where}: matches GNG1103 (course content barred from public)")
    for m in set(EMAIL_RE.findall(txt)):
        if not (contact_ok and m.lower() == CONTACT):
            probs.append(f"{where}: e-mail address {m}")
    for rx in SECRET_RES:
        if rx.search(txt):
            probs.append(f"{where}: looks like a secret ({rx.pattern[:24]})")
    for rx in PATH_RES:
        m = rx.search(txt)
        if m:
            probs.append(f"{where}: absolute path {m.group(0)!r}")
    if str(REPO) in txt:
        probs.append(f"{where}: the build machine's repository path")
    if MK04_RE.search(txt):
        probs.append(f"{where}: restrictive marking (EXPORT_CHECK_SPEC MK-04): {MK04_RE.search(txt).group(0)}")
    head = "\n".join(txt.splitlines()[:20])
    if MK03_RE.search(head) and not where.endswith(".html"):
        probs.append(f"{where}: document marking (EXPORT_CHECK_SPEC MK-03): {MK03_RE.search(head).group(0)}")
    return probs


@dataclass
class DocChoice:
    published: list[dict] = field(default_factory=list)
    withheld: list[tuple[str, str]] = field(default_factory=list)      # (id or source, reason)


def choose_docs(manifest: dict) -> DocChoice:
    """Student documents of downloads.yaml that also pass the content rules."""
    ch = DocChoice()
    excluded = {x["source"] for x in manifest["excluded"]}
    for d in manifest["documents"]:
        if d["audience"] != "student":
            ch.withheld.append((d["id"], "instructor only in downloads.yaml"))
            continue
        if d["source"] in excluded:
            ch.withheld.append((d["id"], "excluded in downloads.yaml"))
            continue
        p = REPO / d["source"]
        if not p.is_file():
            ch.withheld.append((d["id"], "file not in this checkout"))
            continue
        txt = pdf_text(p)
        if txt is None:
            ch.withheld.append((d["id"], "pdftotext unavailable: PDF text cannot be checked"))
            continue
        probs = text_problems(txt, d["source"], contact_ok=True)
        if probs:
            ch.withheld.append((d["id"], "; ".join(sorted({x.split(": ", 1)[1] for x in probs}))))
            continue
        ch.published.append(d)
    # a pair whose other half is withheld keeps its own entry but loses the cross-link
    ids = {d["id"] for d in ch.published}
    for d in ch.published:
        if d.get("pair") not in ids:
            d["pair"] = None
    return ch


def publish_docs(site: Site, docs: list[dict]) -> dict[str, dict]:
    out = {}
    for d in docs:
        p = REPO / d["source"]
        url = site.copy(f"files/docs/{d['id']}.pdf", p, "doc")      # the manifest id: unique, stable
        out[d["id"]] = {**d, "url": url, "size": p.stat().st_size, "filename": p.name}
    return out


def load_videos(vdir: Path | None) -> list[dict]:
    if vdir is None:
        return []
    cat_f = vdir / "catalog.json"
    if not cat_f.is_file():
        return []
    cat = json.loads(cat_f.read_text(encoding="utf-8"))
    vids = []
    for v in cat.get("videos", []):
        if v.get("audience", "all") == "instructors":
            continue
        if not re.match(r"^[a-z0-9][a-z0-9-]{2,40}$", str(v.get("slug", ""))):
            continue
        vids.append(v)
    return vids


def publish_videos(site: Site, vdir: Path, vids: list[dict]) -> None:
    for v in vids:
        for lang, d in (v.get("langs") or {}).items():
            if lang not in LANGS:
                continue
            for k in ("mp4", "vtt", "poster", "transcript"):
                name = d.get(k)
                if not name or "/" in name or name.startswith("."):
                    continue
                src = vdir / v["slug"] / name
                if src.is_file():
                    site.copy(f"files/videos/{v['slug']}/{name}", src, "video", src_label=f"videos:{v['slug']}/{name}")


def page_docs(site: Site, text: Text, docs: dict[str, dict], vids: list[dict], lang: str) -> None:
    cats = ("textbook", "workbook", "reference", "guide")
    secs = []
    for c in cats:
        items = [d for d in docs.values() if d["category"] == c]
        if not items:
            continue
        lis = []
        for d in sorted(items, key=lambda d: (d["title"]["en"], d["lang"] != lang)):
            title = d["title"].get(lang) or d["title"]["en"]
            meta = [text.s("docs.in_en" if d["lang"] == "en" else "docs.in_fr", lang),
                    text.s("docs.pdf", lang, size=human_size(d["size"], lang))]
            if d.get("licence"):
                meta.append(text.s("docs.licence", lang, l=d["licence"]))
            lis.append(f'<li class="ps-doc"><a href="{e(d["url"])}" hreflang="{d["lang"]}" type="application/pdf">'
                       f'{e(title)}</a> <span class="note">({e(", ".join(meta))})</span></li>')
        secs.append(f'<section aria-labelledby="h-{c}"><h2 id="h-{c}">{e(text.s(f"docs.cat.{c}", lang))}</h2>'
                    f'<ul class="ps-docs">{"".join(lis)}</ul></section>')
    # videos
    if vids:
        weeks: dict[int, list] = {}
        for v in sorted(vids, key=lambda v: ((v.get("week") or 99), v.get("order") or 1e4, str(v.get("id")))):
            weeks.setdefault(v.get("week") or 0, []).append(v)
        vs = []
        for w, items in sorted(weeks.items(), key=lambda kv: kv[0] or 99):
            cards = []
            for v in items:
                d = (v.get("langs") or {}).get(lang) or (v.get("langs") or {}).get("en") or {}
                vt, vl = text.bi(v.get("title"), lang, v.get("id", ""))
                vsum, sl = text.bi(v.get("summary"), lang)
                poster = d.get("poster")
                img = (f'<img src="/files/videos/{e(v["slug"])}/{e(poster)}" alt="" loading="lazy">' if poster else "")
                mins = max(1, round(float(d.get("duration") or 0) / 60))
                cards.append(f'<li class="ps-vid">{img}<div><h4><a href="{site.url(lang, f"videos/{v["slug"]}/")}"{lang_attr(vl, lang)}>{e(vt)}</a></h4>'
                             f'<p{lang_attr(sl, lang)}>{e(vsum)}</p><p class="note">{e(text.s("vid.duration", lang, t=mins))} · {e(str(v.get("id", "")))}</p></div></li>')
            head = text.s("docs.week", lang, n=w) if w else text.s("docs.any_week", lang)
            vs.append(f'<h3>{e(head)}</h3><ul class="ps-vids">{"".join(cards)}</ul>')
        vhtml = f'<p>{e(text.s("docs.videos_lead", lang))}</p>' + "".join(vs)
    else:
        vhtml = f'<p class="note">{e(text.s("docs.videos_none", lang))}</p>'
    secs.append(f'<section aria-labelledby="h-videos"><h2 id="h-videos">{e(text.s("docs.videos_h", lang))}</h2>{vhtml}</section>')
    body = (f'<h1>{e(text.s("docs.title", lang))}</h1><p class="lead">{e(text.s("docs.lead", lang))}</p>' + "".join(secs))
    site.page("docs", lang, frame(site, text, lang, "docs", text.s("docs.title", lang), body,
                                  crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("docs.title", lang), None)],
                                  description=text.s("docs.lead", lang)))


def page_video(site: Site, text: Text, v: dict, lang: str) -> None:
    langs = v.get("langs") or {}
    vlang = lang if lang in langs else "en"
    d = langs.get(vlang) or {}
    title, tl = text.bi(v.get("title"), lang, v.get("id", ""))
    summ, sl = text.bi(v.get("summary"), lang)
    base = f"/files/videos/{v['slug']}/"
    poster = f' poster="{e(base + d["poster"])}"' if d.get("poster") else ""
    track = (f'<track kind="captions" srclang="{vlang}" src="{e(base + d["vtt"])}" label="{vlang.upper()}" default>'
             if d.get("vtt") else "")
    chapters = "".join(f'<li><span class="mono">{int(c["start"]) // 60}:{int(c["start"]) % 60:02d}</span> {e(c["title"])}</li>'
                       for c in d.get("chapter_list", []) if isinstance(c, dict) and "start" in c)
    dl = []
    for k, label in (("transcript", "vid.transcript"), ("vtt", "vid.captions"), ("mp4", "vid.mp4")):
        if d.get(k):
            dl.append(f'<li><a href="{e(base + d[k])}" download>{e(text.s(label, lang))}</a></li>')
    body = (f'<h1{lang_attr(tl, lang)}>{e(title)}</h1><p class="lead"{lang_attr(sl, lang)}>{e(summ)}</p>'
            + (f'<p class="note">{e(text.s("vid.other_lang", lang))}</p>' if vlang != lang else "")
            + f'<video class="ps-video" controls preload="metadata"{poster} src="{e(base + d.get("mp4", ""))}" lang="{vlang}">{track}</video>'
            + (f'<section aria-labelledby="h-ch"><h2 id="h-ch">{e(text.s("vid.chapters", lang))}</h2><ol lang="{vlang}">{chapters}</ol></section>' if chapters else "")
            + f'<section aria-labelledby="h-dl"><h2 id="h-dl">{e(text.s("vid.downloads", lang))}</h2><ul>{"".join(dl)}</ul>'
            f'<p class="note">{e(text.s("vid.cc0", lang))}</p></section>'
            f'<p class="note">{e(text.s("vid.questions", lang))}</p>'
            f'<p><a href="{site.url(lang, "docs/")}#h-videos">{e(text.s("vid.all", lang))}</a></p>')
    site.page(f"videos/{v['slug']}", lang, frame(
        site, text, lang, f"videos/{v['slug']}", title, body, section="docs",
        crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("docs.title", lang), site.url(lang, "docs/")), (title, None)],
        description=summ))


@dataclass
class BookChoice:
    shown: list[dict] = field(default_factory=list)
    hidden: list[tuple[str, str]] = field(default_factory=list)
    ebooks: dict[str, list[dict]] = field(default_factory=dict)      # volume id -> docs
    no_ebook: list[tuple[str, str]] = field(default_factory=list)


def choose_books(series: dict, docs: dict[str, dict], manifest: dict) -> BookChoice:
    ch = BookChoice()
    by_source = {d["source"]: d for d in docs.values()}
    excluded = {x["source"]: x["reason"] for x in manifest["excluded"]}
    for v in series.get("volumes") or []:
        if v.get("status") == "draft":
            ch.hidden.append((v["id"], "status draft in books/series.yaml"))
            continue
        ch.shown.append(v)
        got = []
        for lang, stem in (v.get("pdf") or {}).items():
            src = f"design/docs/pdf/{stem}.pdf"
            if src in by_source:
                got.append(by_source[src])
            else:
                ch.no_ebook.append((f"{v['id']} {lang}", excluded.get(src, "not listed for students in downloads.yaml")))
        ch.ebooks[v["id"]] = got
    return ch


def page_books(site: Site, text: Text, series: dict, books: BookChoice, lang: str) -> None:
    lis = []
    for v in books.shown:
        title, tl = text.bi(v.get("title"), lang)
        sub, sbl = text.bi(v.get("subtitle"), lang)
        about, al = text.bi(v.get("about"), lang)
        date, dtl = text.bi(v.get("date"), lang)
        langs = ", ".join(text.s(f"books.lang.{x}", lang) for x in v.get("languages") or [] if x in LANGS)
        ebooks = books.ebooks.get(v["id"]) or []
        if ebooks:
            eb = "<ul>" + "".join(
                f'<li><a href="{e(d["url"])}" hreflang="{d["lang"]}" type="application/pdf">'
                f'{e(text.s("books.download", lang, title=title, language=text.s(f"books.lang.{d["lang"]}", lang), size=human_size(d["size"], lang)))}'
                f'</a>' + (f' <span class="note">({e(text.s("docs.licence", lang, l=d["licence"]))})</span>' if d.get("licence") else "")
                + "</li>" for d in ebooks) + "</ul>"
        else:
            eb = f'<p class="note">{e(text.s("books.not_yet", lang))}</p>'
        strand, _ = text.bi((series.get("strands") or {}).get(v["id"][0]), lang)
        lis.append(
            f'<li class="ps-book" id="book-{e(v["id"].lower())}"><h2><span class="ps-kicker mono">{e(v["id"])}</span> '
            f'<span{lang_attr(tl, lang)}>{e(title)}</span></h2>'
            + (f'<p class="ps-sub"{lang_attr(sbl, lang)}>{e(sub)}</p>' if sub else "")
            + f'<p{lang_attr(al, lang)}>{e(about)}</p><dl class="stats">'
            f'<dt>{e(text.s("books.authors", lang))}</dt><dd>{e(", ".join(v.get("authors") or []))}</dd>'
            f'<dt>{e(text.s("books.langs", lang))}</dt><dd>{e(langs)}</dd>'
            + (f'<dt>{e(text.s("books.date", lang))}</dt><dd{lang_attr(dtl, lang)}>{e(date)}</dd>' if date else "")
            + f'</dl><h3>{e(text.s("books.ebook", lang))}</h3>{eb}</li>')
        del strand
    sname, sl = text.bi(series.get("series_name"), lang)
    body = (f'<h1>{e(text.s("books.title", lang))}</h1><p class="lead">{e(text.s("books.lead", lang))}</p>'
            f'<p{lang_attr(sl, lang)}><strong>{e(sname)}</strong></p><ul class="ps-books">{"".join(lis)}</ul>')
    site.page("books", lang, frame(site, text, lang, "books", text.s("books.title", lang), body,
                                   crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("books.title", lang), None)],
                                   description=text.s("books.lead", lang)))


def page_access(site: Site, text: Text, lang: str) -> None:
    body = (f'<h1>{e(text.s("access.title", lang))}</h1>'
            f'<p class="lead">{e(text.s("access.p1", lang))}</p><p>{e(text.s("access.p2", lang))}</p>'
            + contact_box(site, text, lang)
            + f'<h2>{e(text.s("access.refused_h", lang))}</h2><p>{e(text.s("access.refused", lang))}</p>'
            f'<p><strong>{text.s("contact.line", lang, name=e(CONTACT_NAME), mail=f"<a href=\"mailto:{CONTACT}\">{CONTACT}</a>")}</strong></p>')
    site.page("access", lang, frame(site, text, lang, "access", text.s("access.title", lang), body,
                                    crumbs=[(text.s("nav.home", lang), site.url(lang)), (text.s("access.title", lang), None)],
                                    description=text.s("access.p1", lang)))


def page_404(site: Site, text: Text) -> None:
    """One error page for the bucket: both languages, no language-relative links."""
    body = ""
    for lang in LANGS:
        body += (f'<section lang="{lang}" aria-labelledby="h-nf-{lang}">'
                 f'<{"h1" if lang == "en" else "h2"} id="h-nf-{lang}">{e(text.s("nf.title", lang))}</{"h1" if lang == "en" else "h2"}>'
                 f'<p>{e(text.s("nf.p", lang))}</p><p><a href="{site.url(lang)}">{e(text.s("nf.home", lang))}</a></p></section>')
    html_text = frame(site, text, "en", "", text.s("nf.title", "en"), body)
    html_text = html_text.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">')
    site.write_bytes("404.html", html_text.encode("utf-8"), "generated", "page")


def write_robots(site: Site) -> None:
    if site.robots == "index":
        urls = []
        for path, langs in sorted(site.pages.items()):
            for lang in sorted(langs):
                urls.append(f"<url><loc>{e(site.abs_url(lang, (path + '/') if path else ''))}</loc></url>")
        sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
              + "".join(urls) + "</urlset>\n")
        site.write_bytes("sitemap.xml", sm.encode("utf-8"), "generated", "page")
        rb = f"User-agent: *\nAllow: /\nSitemap: https://{site.domain}/sitemap.xml\n"
    else:
        rb = "User-agent: *\nDisallow: /\n"
    site.write_bytes("robots.txt", rb.encode("utf-8"), "generated", "page")


# ── audit ────────────────────────────────────────────────────────────────────
def git_tracked() -> set[str] | None:
    try:
        r = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True, timeout=60, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return {x for x in r.stdout.decode("utf-8", "replace").split("\0") if x}


def git_unpushed(paths: list[str]) -> list[str] | None:
    """Of ``paths``, those that differ from origin/main (or are absent there). None: no origin/main."""
    try:
        subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "-q", "origin/main"],
                       capture_output=True, check=True, timeout=30)
        r = subprocess.run(["git", "-C", str(REPO), "diff", "--name-only", "origin/main", "--", *paths],
                           capture_output=True, timeout=120, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return [x for x in r.stdout.decode().splitlines() if x]


def audit(site: Site, series: dict, manifest: dict, *, allow_videos: bool) -> tuple[list[str], dict]:
    """Every hard exclusion, on the sources and on the written tree."""
    probs: list[str] = []
    info: dict = {"mk01": [], "untracked": [], "unpushed": None, "draft_mentions": {}}
    excluded = {x["source"] for x in manifest["excluded"]}
    instructor = {d["source"] for d in manifest["documents"] if d["audience"] != "student"}
    tracked = git_tracked()
    draft_folders = [v["folder"] for v in series.get("volumes") or [] if v.get("status") == "draft"]
    draft_titles = [t for v in series.get("volumes") or [] if v.get("status") == "draft"
                    for t in (v.get("title") or {}).values() if t]
    draft_ids = [v["id"] for v in series.get("volumes") or [] if v.get("status") == "draft"]
    own_assets = "deploy/public_site/assets/"
    repo_sources = []
    for s in site.sources:
        if s.src == "generated":
            continue
        if s.src.startswith("videos:"):
            if not allow_videos:
                probs.append(f"{s.dest}: video file without --videos")
            continue
        src = s.src
        if src in ("tools/c2o_web/src/c2o_web/i18n",):
            continue
        repo_sources.append(src)
        if src in excluded:
            probs.append(f"{s.dest}: {src} is excluded in downloads.yaml")
        if src in instructor:
            probs.append(f"{s.dest}: {src} is an instructor document")
        if src.startswith("deploy/") and not src.startswith(own_assets):
            probs.append(f"{s.dest}: {src} comes from deploy/")
        if any(src.startswith(f"books/{f}/") for f in draft_folders):
            probs.append(f"{s.dest}: {src} belongs to a draft volume")
        for rx in FORBIDDEN_SRC:
            if rx.search(src):
                probs.append(f"{s.dest}: {src} is from a workspace, draft or logbook location")
        if REGISTRY_NAME_RE.search(src) or REGISTRY_NAME_RE.search(s.dest):
            probs.append(f"{s.dest}: {src} looks like class-registry data (class lists and accounts are never published)")
        if SECRET_NAMES.search(src) or SECRET_NAMES.search(s.dest):
            probs.append(f"{s.dest}: secret-like file name")
        if GNG_RE.search(src) or GNG_RE.search(s.dest):
            probs.append(f"{s.dest}: GNG1103 in a file name")
        if tracked is not None and src not in tracked:
            info["untracked"].append(src)
            probs.append(f"{s.dest}: {src} is not tracked by git (everything published must already be public in the repository)")
    if tracked is None:
        probs.append("git is not available: cannot check that every source is in the repository")
    else:
        info["unpushed"] = git_unpushed(sorted(set(repo_sources)))
    # the written tree
    for f in sorted(site.out.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(site.out).as_posix()
        if f.is_symlink():
            probs.append(f"{rel}: symbolic link")
        if SECRET_NAMES.search(rel) or GNG_RE.search(rel):
            probs.append(f"{rel}: forbidden file name")
        if REGISTRY_NAME_RE.search(rel):
            probs.append(f"{rel}: class-registry file name")
        if f.suffix.lower() in TEXT_EXT:
            txt = f.read_text(encoding="utf-8", errors="replace")
            probs += text_problems(txt, rel)
            if REGISTRY_MARK_RE.search(txt):
                probs.append(f"{rel}: class-registry data (its \"c2o_registry\" marker)")
            if f.suffix == ".html":
                # the books page and every page's own text never list a draft volume; the worked
                # example's case files and reports may cite one by name (they are public files
                # of the repository), which the report records
                if rel.endswith("books/index.html"):
                    for t in draft_titles:
                        if t in txt:
                            probs.append(f"{rel}: lists the draft volume {t!r}")
                else:
                    for t in draft_titles:
                        if t in txt:
                            info["draft_mentions"].setdefault(t, []).append(rel)
                for fid in draft_ids:
                    if re.search(rf"/books/{re.escape(fid)}[-/]|/drafts?/", txt):
                        probs.append(f"{rel}: links to a draft volume or the draft library")
                probs += html_url_problems(txt, rel, site.domain)
            if MK01_RE.search(txt):
                info["mk01"].append(rel)
        elif f.suffix.lower() == ".pdf":
            pass          # checked before copying (choose_docs)
    return probs, info


HREF_RE = re.compile(r'\b(href|src|action|poster|data|formaction)\s*=\s*"([^"]*)"', re.I)
CSS_URL_RE = re.compile(r"url\(\s*['\"]?([^'\")]+)")


def allowed_external(url: str, domain: str) -> bool:
    if url.startswith("mailto:"):
        return url == f"mailto:{CONTACT}"
    m = re.match(r"^https://([^/?#]+)(/[^\s]*)?$", url)
    if not m:
        return False
    return m.group(1) in {f"app.{domain}", f"tools.{domain}", domain} or (
        m.group(1).endswith(f".{domain}") and m.group(1).split(".")[0] in STR.SCREEN_KEYS)


def html_url_problems(txt: str, rel: str, domain: str) -> list[str]:
    probs = []
    for attr, url in HREF_RE.findall(txt):
        u = html.unescape(url)
        if u.startswith(("/", "#")) or u == "":
            if u.startswith("//"):
                probs.append(f"{rel}: protocol-relative URL {u}")
            continue
        if re.match(r"^[a-z][a-z0-9+.-]*:", u, re.I) or u.startswith("//"):
            if not allowed_external(u, domain):
                probs.append(f"{rel}: external URL in {attr}: {u[:80]}")
        else:
            probs.append(f"{rel}: relative URL {u[:60]} (the site uses root-relative links)")
    if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", txt) and not re.search(r'<script[^>]*type="application/json"', txt):
        probs.append(f"{rel}: inline script (Content-Security-Policy allows only script files)")
    if re.search(r"\sstyle\s*=", txt):
        probs.append(f"{rel}: inline style attribute (Content-Security-Policy style-src 'self')")
    if re.search(r"\son[a-z]+\s*=", txt):
        probs.append(f"{rel}: inline event handler")
    return probs


# ── main ─────────────────────────────────────────────────────────────────────
def git_commit() -> str:
    try:
        r = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=12", "HEAD"], capture_output=True, timeout=30)
        return r.stdout.decode().strip()
    except OSError:
        return ""


def build(out: Path, *, domain: str, videos: Path | None = None, robots: str = "index",
          commit: str | None = None) -> dict:
    if out.exists():
        if not (out / "index.html").exists() and any(out.iterdir()):
            raise SystemExit(f"{out} exists and is not a site build: refusing to empty it")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    site = Site(out=out, domain=domain, robots=robots, commit=git_commit() if commit is None else commit)
    text = Text()
    manifest = load_downloads()
    series = yaml.safe_load(SERIES.read_text(encoding="utf-8"))
    ex = Example(MISSIONS / MISSION_ID)
    ents = entries()
    _GUIDE_KEYS.clear()
    _GUIDE_KEYS.update(en.key for en in ents)
    build_assets(site, text)

    results = {}
    for st in ex.m.thread:
        for run in st.runs:
            for lang in LANGS:
                results[(st.id, run.id, lang)] = ex.run_result(run, lang, text)
    # the SpaceCDF screen's guide shows the concept-study step
    docs_choice = choose_docs(manifest)
    docs = publish_docs(site, docs_choice.published)
    books = choose_books(series, docs, manifest)
    vids = load_videos(videos)
    if videos and vids:
        publish_videos(site, videos, vids)
    for lang in LANGS:
        page_home(site, text, ents, ex, lang)
        page_tools_index(site, text, ents, ex, lang)
        for en in ents:
            page_tool(site, text, en, ents, ex, lang, results)
        page_example(site, text, ex, lang)
        for st in ex.m.thread:
            page_step(site, text, ex, st, lang, results)
        page_docs(site, text, docs, vids, lang)
        for v in vids:
            page_video(site, text, v, lang)
        page_books(site, text, series, books, lang)
        page_access(site, text, lang)
    page_404(site, text)
    write_robots(site)

    probs, info = audit(site, series, manifest, allow_videos=videos is not None)
    if text.missing:
        probs += [f"missing translation: {m}" for m in sorted(set(text.missing))]
    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    report = {
        "domain": domain, "commit": site.commit, "robots": robots,
        "pages": {lang: sum(1 for langs in site.pages.values() if lang in langs) for lang in LANGS},
        "page_paths": sorted(site.pages),
        "files": sum(1 for f in out.rglob("*") if f.is_file()), "bytes": total,
        "bytes_by_top": _sizes(out),
        "docs_published": sorted(d["id"] for d in docs_choice.published),
        "docs_withheld": docs_choice.withheld,
        "books_shown": [v["id"] for v in books.shown], "books_hidden": books.hidden,
        "ebooks": {k: [d["id"] for d in v] for k, v in books.ebooks.items()}, "no_ebook": books.no_ebook,
        "videos": [v["slug"] for v in vids],
        "example": {"id": ex.m.id, "version": ex.m.version, "steps": len(ex.m.thread),
                    "files_verified": len(ex.verified), "manifest_entries": len(ex.m.manifest)},
        "internal_reports_not_published": list(INTERNAL_REPORTS),
        "mk01_review": info["mk01"], "unpushed_sources": info["unpushed"],
        "draft_volume_mentions": {k: len(v) for k, v in info["draft_mentions"].items()},
        "problems": probs,
    }
    return report


def _sizes(out: Path) -> dict[str, int]:
    sizes: dict[str, int] = {}
    for f in out.rglob("*"):
        if f.is_file():
            top = f.relative_to(out).parts[0]
            top = top if (out / top).is_dir() else "(root)"
            sizes[top] = sizes.get(top, 0) + f.stat().st_size
    return dict(sorted(sizes.items()))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the public C2O site (static files).")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--domain", default=os.environ.get("DOMAIN") or "c2o.live")
    ap.add_argument("--videos", type=Path, default=None,
                    help="a folder published by video/ (catalog.json); videos are left out without it")
    ap.add_argument("--robots", choices=("index", "noindex"), default="index",
                    help="let search engines index the site (default) or ask them not to")
    ap.add_argument("--report", type=Path, default=None, help="write the build report (JSON) here")
    ap.add_argument("--keep-on-failure", action="store_true", help="keep the tree when the audit fails")
    a = ap.parse_args(argv)
    if not re.match(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$", a.domain):
        ap.error(f"--domain {a.domain!r} is not a domain name")
    out = a.out.resolve()
    rep = build(out, domain=a.domain, videos=a.videos.resolve() if a.videos else None, robots=a.robots)
    report_path = a.report or out.with_name(out.name + ".report.json")
    report_path.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"public site: {rep['pages']['en']} pages per language, {rep['files']} files, "
          f"{rep['bytes'] / 1e6:.1f} MB -> {out.name}/ (report {report_path.name})")
    for w in rep["docs_withheld"]:
        print(f"  document withheld: {w[0]} ({w[1]})")
    for w in rep["no_ebook"]:
        print(f"  no e-book: {w[0]} ({w[1]})")
    if rep["unpushed_sources"]:
        print(f"  note: {len(rep['unpushed_sources'])} published files differ from origin/main; push before publishing")
    if rep["problems"]:
        print(f"AUDIT FAILED: {len(rep['problems'])} problems", file=sys.stderr)
        for p in rep["problems"][:60]:
            print("  " + p, file=sys.stderr)
        if not a.keep_on_failure:
            shutil.rmtree(out, ignore_errors=True)
        return 2
    print("audit: passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
