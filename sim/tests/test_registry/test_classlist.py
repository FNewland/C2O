"""Class lists: CSV and XLSX, English and French headers, accents, duplicates, accounts."""
from __future__ import annotations

import io
import zipfile

import pytest

from c2o_registry import classlist, model, usernames

DOMAIN = "c2o.live"


def _cls():
    return model.new_class("test-class", "Test class")


def _plan(data: bytes, name="list.csv", cls=None, taken=()):
    rows = classlist.read(data, name)
    return classlist.preview(rows, cls or _cls(), taken=set(taken), domain=DOMAIN)


# ── account names ──────────────────────────────────────────────────────

@pytest.mark.parametrize("given,family,want", [
    ("Amélie", "Tremblay", "amelie.tremblay"),
    ("Jean-François", "Côté", "jean-francois.cote"),
    ("Siobhán", "O'Neill", "siobhan.oneill"),
    ("Mateo", "García López", "mateo.garcia-lopez"),
    ("Zoë", "Nakamura", "zoe.nakamura"),
    ("Søren", "Kierkegård", "soren.kierkegard"),
    ("Łukasz", "Wrzosek", "lukasz.wrzosek"),
    ("Maëlle", "D’Amours", "maelle.damours"),
    ("Jürgen", "Groß", "jurgen.gross"),
])
def test_account_names_drop_accents_and_apostrophes(given, family, want):
    assert usernames.make(given, family) == f"{want}@c2o.live"


def test_collisions_are_numbered_and_reserved_names_avoided():
    a = usernames.make("Sam", "Lee")
    b = usernames.make("Sam", "Lee", [a])
    c = usernames.make("Sam", "Lee", [a, b])
    assert (a, b, c) == ("sam.lee@c2o.live", "sam.lee2@c2o.live", "sam.lee3@c2o.live")
    assert usernames.make("Franz", "Newland") == "franz.newland2@c2o.live"     # reserved
    assert usernames.make("王", "芳") == ""                                     # no Latin letters
    assert usernames.person_id("sam.lee2@c2o.live") == "sam-lee2"


# ── CSV ────────────────────────────────────────────────────────────────

def test_english_csv_keeps_only_the_needed_fields():
    data = (b"Student ID,First Name,Last Name,Email,Language,Career,Program\n"
            b"300111222,Zo\xc3\xab,Nakamura,zoe.n@example.org,English,Undergraduate,BASc\n"
            b"300111223,Ngozi,Okafor,ngozi.o@example.org,EN,Graduate,MEng\n")
    rows = classlist.read(data, "x.csv")
    assert [set(r) for r in rows] == [{"row", "given", "family", "contact", "lang", "level", "notes"}] * 2
    assert "300111222" not in repr(rows)                        # student numbers never kept
    assert (rows[0]["given"], rows[0]["level"], rows[1]["level"]) == ("Zoë", "ug", "grad")


def test_french_headers_semicolons_and_windows_1252():
    text = "Prénom;Nom de famille;Courriel;Langue;Niveau\nAmélie;Tremblay;a.t@example.org;français;1er cycle\n"
    rows = classlist.read(text.encode("cp1252"), "liste.csv")
    assert rows[0]["given"] == "Amélie" and rows[0]["lang"] == "fr" and rows[0]["level"] == "ug"


def test_bom_tab_delimiter_and_one_name_column():
    text = "﻿Nom de l'étudiant\tAdresse électronique\tCours\nCôté, Jean-François\tjf@example.org\tSYS5186\n"
    rows = classlist.read(text.encode("utf-8"), "l.tsv")
    r = rows[0]
    assert (r["given"], r["family"], r["level"]) == ("Jean-François", "Côté", "grad")   # 5xxx course
    assert "lang-default" in r["notes"]


def test_header_row_may_follow_title_lines_and_no_header_is_refused():
    data = b"Class list exported 2027-01-04\n\nGiven name,Family name\nWei,Zhang\n"
    assert classlist.read(data, "x.csv")[0]["family"] == "Zhang"
    with pytest.raises(classlist.ListError):
        classlist.read(b"a,b,c\n1,2,3\n", "x.csv")
    with pytest.raises(classlist.ListError):
        classlist.read(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"0" * 100, "old.xls")


def test_preview_marks_new_duplicates_errors_and_numbered_accounts():
    data = ("first,last,email,language,level\n"
            "Sam,Lee,sam.a@example.org,en,ug\n"
            "Sam,Lee,sam.b@example.org,en,grad\n"        # same name, other person: numbered, checked
            "Sam,Lee,sam.a@example.org,en,ug\n"          # same address: duplicate
            ",Diallo,f.d@example.org,fr,grad\n"          # no given name: error
            "Fatou,Diallo,f.d@example.org,xx,grad\n"     # unknown language: check
            "王,芳,wf@example.org,en,ug\n").encode()     # needs an account by hand
    p = _plan(data)
    st = [(r["status"], r.get("account", "")) for r in p["rows"]]
    assert st[0] == ("new", "sam.lee@c2o.live")
    assert st[1] == ("check", "sam.lee2@c2o.live")
    assert st[2][0] == "duplicate" and st[3][0] == "error" and st[4][0] == "check" and st[5] == ("check", "")
    assert p["counts"] == {"new": 1, "check": 3, "exists": 0, "duplicate": 1, "error": 1}


def test_names_by_hand_and_people_already_in_the_class():
    cls = _cls()
    model.add_person(cls, {"given": "Wei", "family": "Zhang", "contact": "wz@example.org"}, domain=DOMAIN, taken=set())
    data = "first,last,email\nWei,Zhang,WZ@example.org\n王,芳,wf@example.org\n".encode()
    rows = classlist.read(data, "x.csv")
    p = classlist.preview(rows, cls, taken={"wei.zhang@c2o.live"}, domain=DOMAIN, accounts={3: "wang.fang"})
    assert p["rows"][0]["status"] == "exists" and p["rows"][0]["match"] == "wei-zhang"
    assert p["rows"][1]["account"] == "wang.fang@c2o.live"


def test_accounts_taken_in_the_directory_are_avoided():
    p = _plan(b"first,last\nPriya,Raman\n", taken={"priya.raman@c2o.live"})
    assert p["rows"][0]["account"] == "priya.raman2@c2o.live"


# ── XLSX ───────────────────────────────────────────────────────────────

def test_xlsx_from_openpyxl():
    openpyxl = pytest.importorskip("openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Prénom", "Nom", "Courriel préféré", "Langue préférée", "Cycle", "Numéro d'étudiant"])
    ws.append(["Chloé", "Bérubé", "cb@example.org", "Français", "1er cycle", 300123456])
    ws.append(["Étienne", "Gagnon", "eg@example.org", "FR", "2e cycle", 300123457])
    buf = io.BytesIO()
    wb.save(buf)
    rows = classlist.read(buf.getvalue(), "classe.xlsx")
    assert [(r["given"], r["family"], r["lang"], r["level"]) for r in rows] == [
        ("Chloé", "Bérubé", "fr", "ug"), ("Étienne", "Gagnon", "fr", "grad")]
    assert "300123456" not in repr(rows)


def test_xlsx_with_inline_strings_and_no_shared_strings():
    sheet = ('<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             '<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Given name</t></is></c>'
             '<c r="C1" t="inlineStr"><is><t>Family name</t></is></c></row>'
             '<row r="2"><c r="A2" t="inlineStr"><is><t>Inès</t></is></c><c r="C2" t="inlineStr"><is><t>Haddad</t></is></c></row>'
             '</sheetData></worksheet>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", sheet)
    rows = classlist.read(buf.getvalue(), "x.xlsx")
    assert (rows[0]["given"], rows[0]["family"]) == ("Inès", "Haddad")


def test_size_and_zip_bomb_limits():
    with pytest.raises(classlist.ListError):
        classlist.read(b"x" * (classlist.MAX_BYTES + 1), "big.csv")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/worksheets/sheet1.xml", "<a/>" + " " * (classlist.MAX_UNZIPPED + 10))
    with pytest.raises(classlist.ListError):
        classlist.read(buf.getvalue(), "bomb.xlsx")
