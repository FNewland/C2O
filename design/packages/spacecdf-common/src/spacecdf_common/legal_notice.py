"""The shared legal notice (owner ruling 2 of 15 December 2026), English and French.

One place for the whole of SpaceCDF: every output with legal, licensing, spectrum or export
content prints this text (licensing documents, the regulatory generators, the export-control
assessment, the bill of materials). The wording is the working text pending the owner's approval.
It sits between the two markers below so that a script can replace it; keep the markers and keep
each text on the lines between them.
"""
from __future__ import annotations

NOTICE_VERSION = "v1"
MARKER_OPEN = "<!-- legal-notice:v1 -->"
MARKER_CLOSE = "<!-- /legal-notice:v1 -->"

# <!-- legal-notice:v1 -->
LEGAL_NOTICE_EN = (
    "Notice. This material is provided for education. Its statements about law, licensing, spectrum, "
    "export control and other regulatory matters give the author's understanding on the date of writing. "
    "They are not legal advice, they are not guaranteed to be correct or current, and no legal or "
    "export-control office has reviewed them. Before acting on any of them, read the current text of the "
    "law or procedure and confirm with the authority concerned."
)
LEGAL_NOTICE_FR = (
    "Avis. Ce document est fourni à des fins de formation. Ses énoncés sur le droit, les licences, le "
    "spectre, le contrôle des exportations et les autres questions réglementaires présentent la "
    "compréhension de l'auteur à la date de rédaction. Ils ne constituent pas un avis juridique, leur "
    "exactitude et leur actualité ne sont pas garanties, et aucun service juridique ou de contrôle des "
    "exportations ne les a examinés. Avant d'agir sur la base de l'un d'eux, lisez le texte en vigueur de "
    "la loi ou de la procédure et vérifiez auprès de l'autorité compétente."
)
# <!-- /legal-notice:v1 -->

LEGAL_NOTICE: dict[str, str] = {"en": LEGAL_NOTICE_EN, "fr": LEGAL_NOTICE_FR}


def legal_notice(lang: str | None = "en") -> str:
    """The notice in ``lang`` (``fr`` for French, anything else English)."""
    return LEGAL_NOTICE_FR if str(lang or "").lower().startswith("fr") else LEGAL_NOTICE_EN


def legal_notice_block(lang: str | None = None) -> dict[str, str]:
    """The notice as a JSON block: both languages, the version, and ``text`` in ``lang``.

    Outputs that carry no language (a JSON assessment, a BOM) attach the block with both texts;
    a client then shows the one it needs.
    """
    return {"version": NOTICE_VERSION, "en": LEGAL_NOTICE_EN, "fr": LEGAL_NOTICE_FR,
            "text": legal_notice(lang)}


def with_markers(lang: str | None = "en") -> str:
    """The notice wrapped in its markers, for Markdown and HTML outputs."""
    return f"{MARKER_OPEN}\n{legal_notice(lang)}\n{MARKER_CLOSE}"
