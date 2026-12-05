"""The web front-end's own catalogues (``i18n/en.yaml``, ``i18n/fr.yaml``).

Flat maps ``key: text`` with ``{placeholders}``. The French catalogue must hold
every English key (``status()``; the test suite fails otherwise). Tool output
(results, checks) comes in the language the tool was run in (``--lang``).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

LANGS = ("en", "fr")
_DIR = Path(__file__).resolve().parent / "i18n"


@lru_cache(maxsize=None)
def catalogue(lang: str) -> dict[str, str]:
    p = _DIR / f"{lang}.yaml"
    cat = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}
    # Part catalogues (``<lang>_<part>.yaml``, e.g. en_viz.yaml for the charts) are merged in,
    # so separate pieces of work keep separate files.
    for extra in sorted(_DIR.glob(f"{lang}_*.yaml")):
        cat.update(yaml.safe_load(extra.read_text(encoding="utf-8")) or {})
    return cat


def t(key: str, lang: str = "en", **kw) -> str:
    s = catalogue(lang).get(key) or catalogue("en").get(key) or key
    if kw:
        try:
            return s.format(**kw)
        except (KeyError, IndexError, ValueError):
            return s
    return s


def status() -> dict[str, list[str]]:
    en = set(catalogue("en"))
    return {lang: sorted(en - set(catalogue(lang))) for lang in LANGS}


def pick_lang(query: str | None, cookie: str | None, accept: str | None) -> str:
    for v in (query, cookie):
        if v in LANGS:
            return v
    for part in (accept or "").split(","):
        code = part.split(";")[0].strip().lower()[:2]
        if code in LANGS:
            return code
    return "en"
