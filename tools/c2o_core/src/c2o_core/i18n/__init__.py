"""Message catalogues (en/fr) for user-facing strings.

``t(key, lang=None, /, **kw)`` looks the key up in the catalogue for ``lang``
(default: ``$C2O_LANG`` or "en"), falls back to English when the French entry
is missing (counted by :func:`status`), and formats ``{placeholders}``.
Catalogues are flat YAML maps ``key: text``. Tools add their own with
:func:`register`. Identifiers, YAML keys and CLI flags stay English.
"""
from __future__ import annotations

import os
from collections import Counter
from pathlib import Path

import yaml

LANGS = ("en", "fr")
_HERE = Path(__file__).resolve().parent
_dirs: list[Path] = [_HERE]
_cache: dict[str, dict[str, str]] | None = None
_fallbacks: Counter = Counter()


def register(directory: str | Path) -> None:
    """Add a directory holding ``en.yaml`` / ``fr.yaml`` (later dirs override earlier)."""
    global _cache
    _dirs.append(Path(directory))
    _cache = None


def _catalogues() -> dict[str, dict[str, str]]:
    global _cache
    if _cache is None:
        _cache = {lang: {} for lang in LANGS}
        for d in _dirs:
            for lang in LANGS:
                p = d / f"{lang}.yaml"
                if p.is_file():
                    _cache[lang].update(yaml.safe_load(p.read_text(encoding="utf-8")) or {})
    return _cache


def current_lang(lang: str | None = None) -> str:
    lang = lang or os.environ.get("C2O_LANG", "en")
    if lang not in LANGS:
        raise ValueError(f"language must be one of {LANGS}")
    return lang


def t(key: str, lang: str | None = None, /, **kw) -> str:
    """Catalogue text for ``key`` in ``lang`` with ``{placeholders}`` filled from ``kw``.

    ``key`` and ``lang`` are positional-only, so placeholders may be named
    ``key`` or ``lang``. For calls written before 2026-12-04 as
    ``t("k", lang="fr")``: a ``lang=`` keyword is taken as the language when no
    positional language is given and the text has no ``{lang}`` placeholder.
    """
    cats = _catalogues()
    if lang is None and "lang" in kw and kw["lang"] in (*LANGS, None):
        en_text = cats["en"].get(key, "")
        if "{lang}" not in en_text:
            lang = kw.pop("lang")
    lang = current_lang(lang)
    text = cats[lang].get(key)
    if text is None and lang != "en":
        _fallbacks[(lang, key)] += 1
        text = cats["en"].get(key)
    if text is None:
        raise KeyError(f"i18n key {key!r} not in the English catalogue")
    return text.format(**kw) if kw else text


def status() -> dict[str, dict]:
    """Per language: number of keys, keys missing relative to English, fallbacks used."""
    cats = _catalogues()
    en = set(cats["en"])
    out = {}
    for lang in LANGS:
        missing = sorted(en - set(cats[lang]))
        out[lang] = {"keys": len(cats[lang]), "missing": missing,
                     "fallbacks_used": sum(n for (lg, _), n in _fallbacks.items() if lg == lang)}
    return out
