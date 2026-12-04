"""Table cells that render in the report language.

c2o_core's ``render_md`` formats cells with ``str()``; a :class:`Text` cell looks its words up
when it is printed, in the language set by :func:`language` (the CLI wraps its output in it),
so one result renders in English or French.
"""
from __future__ import annotations

import os
from contextlib import contextmanager

from ._core import i18n


class Text:
    __slots__ = ("key", "kw", "en", "fr")

    def __init__(self, key: str = "", kw: dict | None = None, en: str = "", fr: str = ""):
        self.key, self.kw, self.en, self.fr = key, dict(kw or {}), en, fr

    def __str__(self) -> str:
        lang = i18n.current_lang(None)
        if self.key:
            return i18n.t(self.key, lang, **self.kw)
        return self.fr if (lang == "fr" and self.fr) else self.en

    __repr__ = __str__

    def __eq__(self, other) -> bool:
        return str(self) == str(other)

    def __hash__(self) -> int:
        return hash(str(self))


def verdict(v: str) -> Text:
    return Text(f"compliance.verdict.{ {'pass': 'pass', 'FAIL': 'fail', 'open': 'open', 'n/a': 'na'}[v] }")


def yes_no(b: bool) -> Text:
    return Text("compliance.yes" if b else "compliance.no")


@contextmanager
def language(lang: str | None):
    """Set ``C2O_LANG`` for the duration of the block (restored afterwards)."""
    if lang is None:
        yield
        return
    old = os.environ.get("C2O_LANG")
    os.environ["C2O_LANG"] = lang
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("C2O_LANG", None)
        else:
            os.environ["C2O_LANG"] = old


class Join:
    """Cell made of parts (str or Text) joined when printed, so each part renders in the language."""
    __slots__ = ("parts", "sep")

    def __init__(self, parts, sep: str = ""):
        self.parts, self.sep = list(parts), sep

    def __str__(self) -> str:
        return self.sep.join(str(p) for p in self.parts)

    __repr__ = __str__
