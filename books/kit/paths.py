"""Shared locations for every book in the open space book series.

The book sources live in C2O/books/<ID>-<slug>/. Shared assets that other C2O
documents also use (fonts, the figure style, Book 1's figures) stay in
design/docs/assets, and every edition is written to design/docs/pdf, where the
Moodle manifest, the simulator's downloads page and the course builds look.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BOOKS = REPO / "books"
KIT = BOOKS / "kit"
COVER = KIT / "cover"                       # series cover scripts, AIA logo, barcodes, Book 1 cover art
DOCS = REPO / "design" / "docs"
ASSETS = DOCS / "assets"
FONTS = ASSETS / "fonts"
FIGURES = ASSETS / "figures"                # Book 1 and course figures (chapters link ../assets/figures/)
PDF = DOCS / "pdf"                          # every edition of every book
SERIES = BOOKS / "series.yaml"

# WeasyPrint base URL that makes the chapters' ../assets/figures/... links resolve to ASSETS
LEGACY_BASE = str(DOCS / "oer") + "/"


def book(book_id: str) -> Path:
    """Folder of a volume by its series number, e.g. book('O1')."""
    hits = sorted(BOOKS.glob(f"{book_id}-*"))
    if not hits:
        raise FileNotFoundError(f"no book folder for {book_id} in {BOOKS}")
    return hits[0]
