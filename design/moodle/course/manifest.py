"""Course manifest for the ORBIT NORTH open Moodle course (bilingual, ungraded).

Writes manifest.json for build_course.php. Every visible string is a
multilang pair: <span lang="en" class="multilang">…</span><span lang="fr" …>…</span>.
No assignment, quiz or other submission activity is created: the site is
outside the university firewall and holds no graded student work, and the
H5P videos carry no grade item (attempts are tracked for the anonymous
statistics only).

The 12-week term (the default layout) reads WP1's winter 2027 schedule
(schedule.py): sections, release dates, videos per week, handouts, homework
and the after-class notices. The three-week intensive keeps the older
day-by-day plan below (C2O_COURSE_LAYOUT=intensive).

    python3 manifest.py                     # strict: every video, handout and notice must exist
    python3 manifest.py --allow-missing     # list what is missing and leave it out (add it later
                                            # with another build: build_course.php is idempotent)
    python3 manifest.py --bundle DIR [--allow-missing]
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "sim"))
sys.path.insert(0, str(REPO / "video"))
from tools.i18n.typo import fix as fr_fix  # noqa: E402
from c2ovideo import storyboard  # noqa: E402
from c2ovideo.storyboard import tr  # noqa: E402

VIDEOS = Path(os.environ.get("C2O_VIDEO_OUT", REPO / "video/out"))   # same default and override as c2ovideo
DECKS = REPO / "design/moodle/decks/out"
DECK_SRC = REPO / "design/moodle/decks/src"
PDF = Path(os.environ.get("C2O_PDF_DIR", REPO / "design/docs/pdf"))   # rebuild with docs/build_course_books.py first


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def fr(s: str) -> str:
    return fr_fix(s, markdown=False)


def ml(en: str, fr_: str, block: bool = False) -> str:
    """Multilang pair from plain text (escaped; French typography applied)."""
    tag = "div" if block else "span"
    return (f'<{tag} lang="en" class="multilang">{esc(en)}</{tag}>'
            f'<{tag} lang="fr" class="multilang">{esc(fr(fr_))}</{tag}>')


def _blocks(h: str) -> list[tuple[str, str, str]]:
    """Top-level (tag, attrs, inner) blocks of simple, flat HTML."""
    import re
    out = [(m.group(1), m.group(2), m.group(3)) for m in
           re.finditer(r"<(p|ul|div)([^>]*)>(.*?)</\1>", h, re.S)]
    assert "".join(f"<{t}{a}>{i}</{t}>" for t, a, i in out) == re.sub(r">\s+<", "><", h.strip()), h[:80]
    return out


def mlh(en_html: str, fr_html: str) -> str:
    """Multilang pair from ready HTML with the same block structure in both languages.

    The multilang filter needs <span lang> wrappers, and the HTML cleaner breaks a span
    that wraps a list, so the spans go inside each paragraph and list item.
    """
    import re
    sp = lambda a, b: (f'<span lang="en" class="multilang">{a}</span>'
                       f'<span lang="fr" class="multilang">{b}</span>')
    en_html = re.sub(r">\s+<", "><", en_html.strip()); fr_html = re.sub(r">\s+<", "><", fr_html.strip())
    eb, fb = _blocks(en_html), _blocks(fr_html)
    assert [t for t, _, _ in eb] == [t for t, _, _ in fb], (eb, fb)
    out = []
    for (t, a, ie), (_, af, if_) in zip(eb, fb):
        if t == "ul":
            le = re.findall(r"<li>(.*?)</li>", ie, re.S); lf = re.findall(r"<li>(.*?)</li>", if_, re.S)
            assert len(le) == len(lf)
            out.append("<ul>" + "".join(f"<li>{sp(x, y)}</li>" for x, y in zip(le, lf)) + "</ul>")
        elif t == "div":      # an H5P placeholder: one whole div per language
            out.append(sp(f"<div{a}>{ie}</div>", f"<div{af}>{if_}</div>"))
        else:
            out.append(f"<p{a}>{sp(ie, if_)}</p>" if a == af else sp(f"<p{a}>{ie}</p>", f"<p{af}>{if_}</p>"))
    return "".join(out)


LANG_CSS = ("<style>body:not(.lang-fr) .c2o-fr, body.lang-fr .c2o-en{display:none}"
            ".c2o-en table, .c2o-fr table{font-size:.85rem}</style>")


def mlr(en_html: str, fr_html: str) -> str:
    """Multilang pair for rich HTML (headings, ordered lists, tables), which the multilang filter's
    <span> wrappers cannot hold: two blocks, the one for the other language hidden by Moodle's
    body class (lang-en / lang-fr)."""
    return f'{LANG_CSS}<div class="c2o-en" lang="en">{en_html}</div><div class="c2o-fr" lang="fr">{fr_html}</div>'


def p(t: str) -> str:
    return f"<p>{t}</p>"


SB = {sb.id: sb for sb in storyboard.all_storyboards()}

PRACTICE = ("Questions in the video are for practice. Your answers are kept on this site only for anonymous course "
            "statistics; they are never graded.",
            "Les questions de la vidéo servent à s'exercer. Vos réponses ne sont conservées sur ce site que pour des "
            "statistiques anonymes du cours ; elles ne sont jamais notées.")
LANG_NAME = {"en": ("English", "anglais"), "fr": ("French", "français")}

ALLOW_MISSING = bool(os.environ.get("C2O_MANIFEST_DRY"))   # set by --allow-missing too
MISSING: list[str] = []                                      # what the build left out, and why


def missing(what: str) -> None:
    if not ALLOW_MISSING:
        raise SystemExit(f"missing: {what}\n(run with --allow-missing to build without it and list it)")
    MISSING.append(what)
    print(f"MISSING: {what}", file=sys.stderr)


def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


_PKG_CACHE: dict = {}


def check_package(pkg: Path, lang: str) -> dict:
    key = (str(pkg), lang, pkg.stat().st_mtime_ns if pkg.exists() else None)
    if key not in _PKG_CACHE:
        try:
            _PKG_CACHE[key] = _check_package(pkg, lang)
        except ValueError as e:
            _PKG_CACHE[key] = e
    r = _PKG_CACHE[key]
    if isinstance(r, ValueError):
        raise r
    return dict(r)


def _check_package(pkg: Path, lang: str) -> dict:
    """An H5P package is usable when it is a zip whose h5p.json names the expected language and
    whose content carries a non-empty video. Returns what build_course.php and the verify script
    check again on the server: sha1 (Moodle's contenthash), size, language, video file."""
    if not pkg.exists():
        raise ValueError("not built")
    if pkg.stat().st_size == 0:
        raise ValueError("empty file")
    try:
        with zipfile.ZipFile(pkg) as z:
            hj = json.loads(z.read("h5p.json"))
            cj = json.loads(z.read("content/content.json"))
            files = (((cj.get("interactiveVideo") or {}).get("video") or {}).get("files") or [{}])
            vpath = "content/" + str(files[0].get("path", ""))
            vsize = z.getinfo(vpath).file_size if vpath in z.namelist() else 0
    except (zipfile.BadZipFile, KeyError, ValueError) as e:
        raise ValueError(f"not a readable H5P package ({e})")
    if hj.get("language") != lang:
        raise ValueError(f"h5p.json says language {hj.get('language')!r}, expected {lang!r}")
    if vsize <= 0:
        raise ValueError(f"no video inside ({vpath})")
    return {"sha1": sha1(pkg), "size": pkg.stat().st_size, "lang": lang, "video": vpath}


def video_items(vid: str, schedule_title: dict | None = None, optional: bool = False) -> list[dict]:
    """One tracked H5P activity per language (mod_h5pactivity), idnumbers <VIDEO>-EN and <VIDEO>-FR.
    Attempts are recorded for the anonymous statistics; there is no grade item. A video whose
    storyboard or package is missing is listed in MISSING and left out (with --allow-missing)."""
    sb = SB.get(vid)
    if sb is None:
        missing(f"video {vid}: no storyboard in video/storyboards (both languages left out)")
        return []
    slug = sb.slug
    out = []
    for lang in ("en", "fr"):
        pkg = VIDEOS / slug / f"{slug}.{lang}.h5p"
        try:
            info = check_package(pkg, lang)
        except ValueError as e:
            missing(f"video {vid}-{lang.upper()}: {pkg} {e}")
            continue
        summ_en = tr(sb.raw.get("summary") or {}, "en") or ""
        summ_fr = fr(tr(sb.raw.get("summary") or {}, "fr") or "")
        intro = mlh(p(esc(summ_en)) + f'<p class="small text-muted">{esc(PRACTICE[0])}</p>',
                    p(esc(summ_fr)) + f'<p class="small text-muted">{esc(fr(PRACTICE[1]))}</p>')
        ln_en, ln_fr = LANG_NAME[lang]
        kind_en, kind_fr = ("Optional video", "Vidéo facultative") if optional else ("Video", "Vidéo")
        name = ml(f"{kind_en} · {tr(sb.title, 'en')} · {ln_en}", f"{kind_fr} · {tr(sb.title, 'fr')} · {ln_fr}")
        out.append({"type": "h5pactivity", "name": name, "intro": intro, "lang": lang, "video": vid, "optional": optional,
                    "graded": False,          # no grade item; completion = the video was opened
                    "file": {"name": pkg.name, "path": str(pkg)}, "package": info,
                    "idnumber": f"{vid}-{lang.upper()}"})
    return out


def deck_title(did: str) -> tuple[str, str]:
    import yaml
    d = yaml.safe_load((DECK_SRC / f"{did}.yaml").read_text())
    return d["title"]["en"], d["title"]["fr"]


def pdf_viewer(fname: str, label: str) -> str:
    return (f'<p><a href="@@PLUGINFILE@@/{fname}">{esc(label)}</a></p>'
            f'<p><iframe src="@@PLUGINFILE@@/{fname}" title="{esc(label)}" '
            f'style="width:100%;height:640px;border:1px solid #ccc"></iframe></p>')


def deck_item(did: str) -> dict:
    en, fr_ = deck_title(did)
    files = []
    for lang in ("en", "fr"):
        f = DECKS / f"{did}.{lang}.pdf"
        assert f.exists(), f
        files.append({"name": f"ORBIT_NORTH_{did}_{lang.upper()}.pdf", "path": str(f)})
    content = mlh(pdf_viewer(files[0]["name"], "Download the slides (PDF)"),
                  pdf_viewer(files[1]["name"], fr("Télécharger les diapositives (PDF)")))
    return {"type": "page", "name": ml("Slides · " + en, "Diapositives · " + fr_), "content": content,
            "files": files, "idnumber": f"DECK-{did}"}


def doc_list_item(name_en, name_fr, intro_en, intro_fr, docs, idnumber) -> dict:
    """A page listing PDFs, one list per language. docs: [(label_en, label_fr, en_path, fr_path)]."""
    files, li = [], {"en": [], "fr": []}
    for le, lf, pe, pf in docs:
        for lang, path, label in (("en", pe, le), ("fr", pf, lf)):
            path = Path(path)
            if not path.exists():
                missing(f"{idnumber}: {path}")
                continue
            if all(f["name"] != path.name for f in files):   # one file may serve both languages (Book 2 fallback)
                files.append({"name": path.name, "path": str(path)})
            b = path.stat().st_size
            size = (f"{b / 1e6:.1f} " + ("MB" if lang == "en" else "Mo")) if b >= 1e6 else \
                   (f"{b / 1e3:.0f} " + ("KB" if lang == "en" else "ko"))
            lab = label if lang == "en" else fr(label)
            li[lang].append(f'<li><a href="@@PLUGINFILE@@/{path.name}">{esc(lab)}</a> '
                            f'&nbsp;<span class="text-muted">(PDF, {size})</span></li>')
    if not files:
        return None
    content = mlh(p(esc(intro_en)) + "<ul>" + "".join(li["en"]) + "</ul>",
                  p(esc(fr(intro_fr))) + "<ul>" + "".join(li["fr"]) + "</ul>")
    return {"type": "page", "name": ml(name_en, name_fr), "content": content, "files": files,
            "idnumber": idnumber}


class Summary:
    """A section summary kept as its parts, so the 12-week layout can give the same
    section its own agenda lines (lecture and studio instead of morning and afternoon)."""

    def __init__(self, theme_en, theme_fr, lines, reading):
        self.theme_en, self.theme_fr, self.lines, self.reading = theme_en, theme_fr, lines, reading

    def render(self, lines=None) -> str:
        return _summary_html(self.theme_en, self.theme_fr, lines or self.lines, self.reading)


def summary(theme_en, theme_fr, lines, reading) -> Summary:
    return Summary(theme_en, theme_fr, lines, reading)


def _summary_html(theme_en, theme_fr, lines, reading):
    """Section summary: theme, agenda lines [(en, fr)], readings: one (en, fr) pair or a list of
    pairs (one line each, e.g. Book 1 and Book 2)."""
    readings = [reading] if isinstance(reading, tuple) else list(reading)

    def block(lang):
        t = theme_en if lang == "en" else fr(theme_fr)
        items = "".join(f"<li>{esc(a if lang == 'en' else fr(b))}</li>" for a, b in lines)
        lab = "Reading" if lang == "en" else "Lecture"
        sep = "\u00a0: " if lang == "fr" else ": "
        reads = "".join(f"<p><em>{lab}</em>{sep}{esc(r[0] if lang == 'en' else fr(r[1]))}</p>" for r in readings)
        return f"<p><strong>{esc(t)}</strong></p><ul>{items}</ul>{reads}"
    return mlh(block("en"), block("fr"))


# The two open textbooks (CC BY 4.0) of the series, EN and FR editions:
#   Book 1 Concurrent Spacecraft Design (final)      design/docs/pdf/Concurrent_Spacecraft_Design_OER{,_FR}.pdf
#   Book 2 Spacecraft Mission Operations (Jan 2027)  design/docs/pdf/Spacecraft_Mission_Operations{,_FR}.pdf
# Book 1 Ch 19 is now the design-phase rehearsal; the operations cards and phases are in Book 2.
# (The old "course textbook with the operations part", SpaceCDF_Textbook.pdf, is withdrawn: author decision D2.)
OER = ("Book 1, Concurrent Spacecraft Design: ", "Livre 1, Conception concourante d'engins spatiaux : ")
OPS = ("Book 2, Spacecraft Mission Operations: ", "Livre 2, Exploitation des missions spatiales : ")


def oer(ch_en: str, ch_fr: str) -> tuple[str, str]:
    return OER[0] + ch_en, OER[1] + ch_fr


def ops(ch_en: str, ch_fr: str) -> tuple[str, str]:
    return OPS[0] + ch_en, OPS[1] + ch_fr


BOOK2_EN = PDF / "Spacecraft_Mission_Operations.pdf"
BOOK2_FR = PDF / "Spacecraft_Mission_Operations_FR.pdf"     # French edition, due January 2027 (build_ops.py --lang fr)


def book2_docs() -> list[tuple]:
    """Book 2 in both language slots. Until the French edition is built, the FR slot carries the
    English PDF with a clear label, and the build warns instead of failing (author decision D1,
    29 Nov 2026: the target is both real PDFs)."""
    if BOOK2_FR.exists():
        return [("Spacecraft Mission Operations (English)", "Exploitation des missions spatiales (français)",
                 BOOK2_EN, BOOK2_FR)]
    print(f"WARNING: {BOOK2_FR} not found: the French slot of Book 2 falls back to the English PDF. "
          "Build it with books/O1-spacecraft-mission-operations/build_ops.py --lang fr before uploading.", file=sys.stderr)
    return [("Spacecraft Mission Operations (English)",
             "Spacecraft Mission Operations (version anglaise ; édition française en préparation)",
             BOOK2_EN, BOOK2_EN)]


W3 = PDF / "en", PDF / "fr"


def w3(stem: str) -> tuple[str, str]:
    return str(W3[0] / f"ORBIT_NORTH_W3_{stem}.pdf"), str(W3[1] / f"ORBIT_NORTH_W3_{stem}_FR.pdf")


SECTIONS = [
    {
        "name": ml("Week 1 · Day 1 — Canada in space, onboarding and the concurrent design method",
                   "Semaine 1 · Jour 1 — Le Canada dans l'espace, accueil et méthode de conception concurrente"),
        "summary": summary(
            "Canada's space sector past, present and emerging; teams and roles; a first look at regulation; the SpaceCDF platform.",
            "Le secteur spatial canadien d'hier, d'aujourd'hui et de demain ; équipes et rôles ; premier regard sur la réglementation ; la plateforme SpaceCDF.",
            [("Morning: Canadian space ecosystem and course onboarding; team formation and role assignment",
              "Matin : écosystème spatial canadien et accueil du cours ; formation des équipes et attribution des rôles"),
             ("Afternoon: regulatory teaser; concurrent design method; teams open a mission file",
              "Après-midi : survol réglementaire ; méthode de conception concurrente ; les équipes ouvrent un dossier de mission")],
            oer("chapters 1 and 2 (2.1–2.4)", "chapitres 1 et 2 (2.1 à 2.4)")),
        "items": ["DECK:L01", "DECK:L02", "V-DES-01", "V-DES-02", "V-SCDF-01", "V-SCDF-14"],
    },
    {
        "name": ml("Week 1 · Day 2 — Mission architecture, concept and the informal MCR",
                   "Semaine 1 · Jour 2 — Architecture de mission, concept et MCR informelle"),
        "summary": summary(
            "From a mission need to concept v0 and a first concept of operations, presented at an informal Mission Concept Review.",
            "D'un besoin de mission au concept v0 et à un premier concept d'opérations, présentés à une revue de concept de mission informelle.",
            [("Morning: mission alternatives trade; ConOps v0; first parametric budgets",
              "Matin : étude des options de mission ; ConOps v0 ; premiers bilans paramétriques"),
             ("Afternoon: concept refinement; risk register opened; informal MCR",
              "Après-midi : affinage du concept ; ouverture du registre des risques ; MCR informelle")],
            oer("chapter 4", "chapitre 4")),
        "items": ["DECK:L03", "V-DES-03", "V-SCDF-08", "V-SCDF-17", "V-SCDF-06", "V-SCDF-07"],
    },
    {
        "name": ml("Week 2 · Day 1 — Concept lock and the Canadian regulatory landscape",
                   "Semaine 2 · Jour 1 — Concept figé et paysage réglementaire canadien"),
        "summary": summary(
            "Close the MCR actions, lock concept v1, write top-level requirements; then the rules every Canadian mission meets.",
            "Clore les actions de la MCR, figer le concept v1, rédiger les exigences de haut niveau ; puis les règles que rencontre toute mission canadienne.",
            [("Morning: MCR action closure; concept v1; programmatic envelope; risk register v0",
              "Matin : clôture des actions de la MCR ; concept v1 ; enveloppe programmatique ; registre des risques v0"),
             ("Afternoon: remote sensing licences, spectrum, export control, debris; the two-page regulatory brief",
              "Après-midi : licences de télédétection, spectre, contrôle des exportations, débris ; la note réglementaire de deux pages")],
            oer("chapter 2 (2.5 onward) and chapter 3", "chapitre 2 (à partir de 2.5) et chapitre 3")),
        "items": ["DECK:L04", "V-SCDF-11", "DECK:L05", "V-SCDF-21"],
    },
    {
        "name": ml("Week 2 · Day 2 — CDF Day 1: System-V, requirements and first budgets",
                   "Semaine 2 · Jour 2 — Jour 1 de CDF : cycle en V, exigences et premiers bilans"),
        "summary": summary(
            "Requirements that say what, not how; a function tree; mass, power, data and link budgets with margins.",
            "Des exigences qui disent quoi, et non comment ; un arbre fonctionnel ; bilans de masse, d'énergie, de données et de liaison avec marges.",
            [("System-V briefing; tailoring; lifecycle gate map", "Présentation du cycle en V ; adaptation ; carte des jalons du cycle de vie"),
             ("SMART requirements; functional decomposition; first parametric budgets",
              "Exigences SMART ; décomposition fonctionnelle ; premiers bilans paramétriques")],
            oer("chapters 5, 6 and 8", "chapitres 5, 6 et 8")),
        "items": ["DECK:L06", "V-DES-04", "V-SCDF-04", "V-SCDF-12", "V-DES-06", "V-SCDF-02", "V-SCDF-18",
                  "V-SCDF-22"],
    },
    {
        "name": ml("Week 2 · Day 3 — CDF Day 2: orbit, power, AOCS and thermal",
                   "Semaine 2 · Jour 3 — Jour 2 de CDF : orbite, énergie, SCAO et thermique"),
        "summary": summary(
            "The orbit trade, array and battery sizing, attitude determination and control, and thermal control concepts.",
            "Le compromis d'orbite, le dimensionnement des panneaux et de la batterie, la détermination et le contrôle d'attitude, et les concepts de contrôle thermique.",
            [("Orbit selection trade", "Compromis de choix d'orbite"),
             ("Power, AOCS and thermal subsystem decisions, logged in the CDF",
              "Décisions des sous-systèmes énergie, SCAO et thermique, consignées dans la CDF")],
            oer("chapters 7, 9 and 10", "chapitres 7, 9 et 10")),
        "items": ["DECK:L07", "V-DES-05", "V-DES-07", "V-CON-02", "V-SCDF-19", "V-DES-09", "V-DES-08"],
    },
    {
        "name": ml("Week 2 · Day 4 — CDF Day 3: comms, structure, propulsion and trade studies",
                   "Semaine 2 · Jour 4 — Jour 3 de CDF : télécoms, structure, propulsion et études de compromis"),
        "summary": summary(
            "Link budget and band selection with its licensing consequences; structure and deployer fit; propulsion; two formal trades.",
            "Bilan de liaison et choix de bande avec ses conséquences de licence ; structure et compatibilité avec le déployeur ; propulsion ; deux compromis formels.",
            [("Link budget; ground-station planning; band selection and regulatory check",
              "Bilan de liaison ; planification des stations sol ; choix de bande et vérification réglementaire"),
             ("Structure, propulsion; link-band and propulsion trade studies; equipment selection",
              "Structure, propulsion ; études de compromis de bande et de propulsion ; sélection d'équipement")],
            oer("chapters 11, 12 and 13", "chapitres 11, 12 et 13")),
        "items": ["DECK:L08", "V-DES-10", "V-SCDF-03", "V-DES-14", "V-SCDF-13", "V-SCDF-09", "V-SCDF-10"],
    },
    {
        "name": ml("Week 2 · Day 5 — CDF Day 4: integration, V&V, cost, risk and the PDR",
                   "Semaine 2 · Jour 5 — Jour 4 de CDF : intégration, V et V, coûts, risques et PDR"),
        "summary": summary(
            "Close the interfaces, build the verification matrix, estimate cost, close the risk register, and present a PDR-style review.",
            "Fermer les interfaces, établir la matrice de vérification, estimer les coûts, clore le registre des risques et présenter une revue de type PDR.",
            [("Morning: interfaces, V&V matrix, test planning, cost, risk closure",
              "Matin : interfaces, matrice V et V, planification des essais, coûts, clôture des risques"),
             ("Afternoon: SpaceCDF optimiser; document export; PDR-style review",
              "Après-midi : optimiseur SpaceCDF ; export des documents ; revue de type PDR")],
            oer("chapters 14, 15 and 16", "chapitres 14, 15 et 16")),
        "items": ["DECK:L09", "V-SCDF-05", "V-SCDF-20", "V-DES-12", "V-DES-13", "V-DES-11", "V-SCDF-23",
                  "V-SCDF-15", "V-SCDF-24"],
    },
    {
        "name": ml("Week 3 · Day 1 — Operations concept: ground segment and mission control",
                   "Semaine 3 · Jour 1 — Concept d'opérations : segment sol et contrôle de mission"),
        "summary": summary(
            "Meet EOSAT-1, the mission control system and the mission planner; passes, packets and telecommands.",
            "Découvrir EOSAT-1, le système de contrôle de mission et le planificateur ; passages, paquets et télécommandes.",
            [("Ground segment architecture; MCS familiarisation; operations procedures",
              "Architecture du segment sol ; prise en main du MCS ; procédures d'exploitation"),
             ("Pass planning and scheduling; telecommand and telemetry definition; the Week 3 scenarios",
              "Planification et ordonnancement des passages ; définition des télécommandes et de la télémesure ; les scénarios de la semaine 3")],
            [oer("chapters 17 and 18", "chapitres 17 et 18"),
             ops("chapters 1–3, 6 and 8; Appendix C (flying the cards on the simulator)",
                 "chapitres 1 à 3, 6 et 8 ; annexe C (exécuter les fiches sur le simulateur)")]),
        "items": ["DECK:L10", "V-CON-05", "V-CON-06", "V-PLN-01", "V-OPS-01", "W3DOCS:tools"],
    },
    {
        "name": ml("Week 3 · Day 2 — Mission operations training",
                   "Semaine 3 · Jour 2 — Formation à l'exploitation de mission"),
        "summary": summary(
            "Console positions, the voice loop, anomaly response and flight dynamics; dry runs of LEOP, nominal and contingency passes.",
            "Postes de console, boucle vocale, réponse aux anomalies et dynamique du vol ; répétitions de passages LEOP, nominaux et de contingence.",
            [("Positions and responsibilities; shift structure and handover; communication protocols",
              "Postes et responsabilités ; organisation des quarts et passation ; protocoles de communication"),
             ("Anomaly response; flight dynamics; dry runs", "Réponse aux anomalies ; dynamique du vol ; répétitions")],
            [ops("chapters 4 and 5; chapter 13 (§13.3–13.4, training and simulation campaigns); chapter 17 §17.1–17.3 (the anomaly method and fault management)",
                 "chapitres 4 et 5 ; chapitre 13 (§13.3 à 13.4, formation et campagnes de simulation) ; chapitre 17, §17.1 à 17.3 (la méthode face aux anomalies et la gestion des pannes)"),
             oer("chapter 18 (operations and FDIR from the design side)", "chapitre 18 (exploitation et FDIR, côté conception)")]),
        "items": ["DECK:L11", "V-OPS-03", "V-CON-04", "V-OPS-02", "W3DOCS:training"],
    },
    {
        "name": ml("Week 3 · Day 3 — Simulation day 1: LEOP and commissioning",
                   "Semaine 3 · Jour 3 — Jour de simulation 1 : LEOP et mise en service"),
        "summary": summary(
            "One team flies LEOP and commissioning while the other observes and critiques; anomalies are injected in real time.",
            "Une équipe mène la LEOP et la mise en service pendant que l'autre observe et critique ; des anomalies sont injectées en temps réel.",
            [("Full-day simulated LEOP and commissioning shift", "Quart simulé de LEOP et de mise en service sur toute la journée"),
             ("Structured observer critique; debrief and lessons learned", "Critique structurée des observateurs ; débriefing et leçons apprises")],
            [ops("chapters 12, 14 and 15 (cards LEOP-001 to 007 and COM-001 to 013); Appendix A (card catalogue)",
                 "chapitres 12, 14 et 15 (fiches LEOP-001 à 007 et COM-001 à 013) ; annexe A (catalogue des fiches)")]),
        "items": ["DECK:L12", "V-OPS-04", "V-OPS-05", "V-OPS-06", "V-OPS-07", "V-OPS-08", "V-OPS-09",
                  "V-OPS-12", "V-OPS-13", "W3DOCS:sim"],
    },
    {
        "name": ml("Week 3 · Day 4 — Simulation day 2: nominal operations and contingency",
                   "Semaine 3 · Jour 4 — Jour de simulation 2 : exploitation nominale et contingence"),
        "summary": summary(
            "Teams swap roles: routine passes, operator checks, and contingencies worked from symptom to ticket.",
            "Les équipes échangent les rôles : passages de routine, vérifications d'opérateur, et contingences traitées du symptôme à la fiche.",
            [("Full-day simulated nominal and contingency operations", "Exploitation nominale et de contingence simulée sur toute la journée"),
             ("Debrief", "Débriefing")],
            [ops("chapters 16 and 18; chapter 17 §17.4–17.9; §10.5 (ground or spacecraft?, for CTG-019)",
                 "chapitres 16 et 18 ; chapitre 17, §17.4 à 17.9 ; §10.5 (le sol ou le satellite ?, pour CTG-019)")]),
        "items": ["DECK:L13", "V-OPS-10", "V-OPS-11"],
    },
    {
        "name": ml("Week 3 · Day 5 — Debrief, synthesis and pathways",
                   "Semaine 3 · Jour 5 — Débriefing, synthèse et parcours"),
        "summary": summary(
            "A structured debrief led by the student Flight Directors, course synthesis, pathways into the sector, and the final mission review.",
            "Un débriefing structuré mené par les directeurs de vol étudiants, la synthèse du cours, les parcours dans le secteur, et la revue de mission finale.",
            [("Morning: debrief, observer presentations, lessons-learned synthesis",
              "Matin : débriefing, présentations des observateurs, synthèse des leçons apprises"),
             ("Afternoon: course synthesis, pathways, final mission review",
              "Après-midi : synthèse du cours, parcours, revue de mission finale")],
            [oer("Part IV, the engineering position reference", "partie IV, la référence des postes d'ingénierie"),
             ops("§1.6 (from EOSat-3U to EOSAT-1); §11.6–11.7 (anomaly reports and lessons learned); §13.4.5 (from findings to changes)",
                 "§1.6 (d'EOSat-3U à EOSAT-1) ; §11.6 à 11.7 (rapports d'anomalie et leçons apprises) ; §13.4.5 (des constats aux modifications)")]),
        "items": ["DECK:L14"],
    },
]


# ── Layout ───────────────────────────────────────────────────────────────────────────────
# "term": the 12-week winter 2027 offering, built from WP1's schedule.yaml (term_sections below).
# "intensive": the three-week summer course, day by day (SECTIONS above).
LAYOUT = os.environ.get("C2O_COURSE_LAYOUT", "term")


W3DOCS = {
    "tools": ("Week 3 handout · Student tool reference", "Document de la semaine 3 · Référence des outils",
              "The tools you will use on console: the mission control system, the mission planner and the procedure panel.",
              "Les outils que vous utiliserez à la console : le système de contrôle de mission, le planificateur et le panneau des procédures.",
              [("Student tool reference", "Référence des outils pour les étudiants", *w3("Student_Tool_Reference"))]),
    "training": ("Week 3 handouts · Training days", "Documents de la semaine 3 · Journées de formation",
                 "Handouts for the two operations training days.",
                 "Les documents des deux journées de formation à l'exploitation.",
                 [("Training day 1", "Journée de formation 1", *w3("Training_Day1")),
                  ("Training day 2", "Journée de formation 2", *w3("Training_Day2"))]),
    "sim": ("Week 3 handouts · Simulation days", "Documents de la semaine 3 · Journées de simulation",
            "Bring these to both simulation days: the procedure quick reference for operators, the peer-review worksheets for observers.",
            "Apportez-les aux deux journées de simulation : l'aide-mémoire des procédures pour les opérateurs, les feuilles d'évaluation par les pairs pour les observateurs.",
            [("Procedure quick reference", "Aide-mémoire des procédures", *w3("Student_Procedure_Quickref")),
             ("Peer-review worksheets", "Feuilles d'évaluation par les pairs", *w3("Peer_Review_Worksheets"))]),
}


def expand(token: str) -> dict:
    if token.startswith("DECK:"):
        return deck_item(token[5:])
    if token.startswith("W3DOCS:"):
        k = token[7:]
        ne, nf, ie, if_, docs = W3DOCS[k]
        if LAYOUT == "term":           # the operations weeks, not the intensive's week 3
            ne = ne.replace("Week 3 handouts", "Operations handouts").replace("Week 3 handout", "Operations handout")
            nf = nf.replace("Documents de la semaine 3", "Documents d'exploitation").replace(
                "Document de la semaine 3", "Document d'exploitation")
        return doc_list_item(ne, nf, ie, if_, docs, f"W3DOCS-{k}")
    raise ValueError(token)


def expand_all(token: str) -> list[dict]:
    if token.startswith("V-"):
        return video_items(token)
    return [expand(token)]


WELCOME_EN = """<p><strong>ORBIT NORTH</strong> is a three-week course in space mission design and operations: two weeks designing a CubeSat mission concurrently, then a week flying one, EOSAT-1, in a simulated mission control room.</p>
<p>This site holds the course material: lecture slides, short videos with practice questions, handouts and two open textbooks (design, and mission operations), organised day by day. Switch between English and French with the language menu at the top of the page; everything here exists in both languages.</p>
<p><strong>Nothing on this site is graded, and there is nowhere to submit work.</strong> Graded deliverables go through the university's own systems. The team workspace at the end of the course is for preparing material your team chooses to share publicly.</p>"""

WELCOME_FR = """<p><strong>ORBIT NORTH</strong> est un cours de trois semaines en conception et exploitation de missions spatiales : deux semaines à concevoir une mission CubeSat en mode concurrent, puis une semaine à en piloter une, EOSAT-1, dans une salle de contrôle de mission simulée.</p>
<p>Ce site rassemble le matériel du cours : diapositives, courtes vidéos avec questions d'entraînement, documents et deux manuels libres (conception, et exploitation des missions), organisés jour par jour. Passez de l'anglais au français avec le menu de langue en haut de la page ; tout le contenu existe dans les deux langues.</p>
<p><strong>Rien sur ce site n'est noté, et aucun travail n'y est remis.</strong> Les livrables notés passent par les systèmes de l'université. L'espace d'équipe, à la fin du cours, sert à préparer ce que votre équipe choisit de partager publiquement.</p>"""

WELCOME_TERM_EN = """<p><strong>ORBIT NORTH</strong> is a 12-week course in space mission design and operations. In weeks 1 to 5 the class designs a small spacecraft mission together in SpaceCDF, from the mission need to the subsystems; week 6 is the Preliminary Design Review. Weeks 7 to 9 are operations training on EOSAT-1 in a simulated mission control room, weeks 10 and 11 are full simulations of a routine operations day, and week 12 reviews the whole mission. Each week's section shows first what is required before class (30 minutes of video at most, or a chapter), then optional resources.</p>
<p>This site holds the course material: short videos with practice questions, handouts and templates, the assignment pages and two open textbooks. Each week's section opens on its own, at 20:45 on the evening of the previous class, together with that evening's notice. Switch between English and French with the language menu at the top of the page; everything here exists in both languages.</p>
<p><strong>Nothing on this site is graded, and nothing is submitted here.</strong> Graded work goes to Brightspace; each assignment page ends with the Brightspace folder and file name to use.</p>"""

WELCOME_TERM_FR = """<p><strong>ORBIT NORTH</strong> est un cours de 12 semaines en conception et exploitation de missions spatiales. Des semaines 1 à 5, la classe conçoit ensemble une petite mission spatiale dans SpaceCDF, du besoin de mission aux sous-systèmes ; la semaine 6 est la revue de conception préliminaire. Les semaines 7 à 9 sont consacrées à la formation à l'exploitation d'EOSAT-1 dans une salle de contrôle de mission simulée, les semaines 10 et 11 à des simulations complètes d'une journée d'opérations de routine, et la semaine 12 à la revue de toute la mission. La section de chaque semaine présente d'abord ce qui est obligatoire avant le cours (au plus 30 minutes de vidéo, ou un chapitre), puis des ressources facultatives.</p>
<p>Ce site rassemble le matériel du cours : courtes vidéos avec questions d'entraînement, documents et gabarits, pages des travaux et deux manuels libres. La section de chaque semaine s'ouvre d'elle-même, à 20 h 45 le soir du cours précédent, en même temps que l'avis de ce soir-là. Passez de l'anglais au français avec le menu de langue en haut de la page ; tout le contenu existe dans les deux langues.</p>
<p><strong>Rien sur ce site n'est noté, et rien n'y est remis.</strong> Les travaux notés vont dans Brightspace ; chaque page de travail se termine par le dossier Brightspace et le nom de fichier à utiliser.</p>"""

VIDEO_HELP_TERM_EN = """<p>Each video comes in English and in French: open either one. The video pauses at a few questions: answer them to check your understanding, then carry on. Your answers are kept on this site only for anonymous course statistics; they are never graded.</p>
<p>The videos of a week open with that week's section. The week's page lists which ones to watch before class and which are homework; within a week you can watch them in any order.</p>
<ul><li>Captions are on by default; use the CC button to turn them off.</li>
<li>Chapters (the bookmark button) jump to each step.</li>
<li>A check mark appears next to a video once you have opened it.</li>
<li>In the SpaceCDF videos, the tabs for the spacecraft (Modes, Electrical, Data and others) appear once the spacecraft is selected. If a video opens a tab you cannot see, use the button "tabs not offered here": it says where the tab lives and opens it there.</li></ul>"""

VIDEO_HELP_TERM_FR = """<p>Chaque vidéo existe en anglais et en français : ouvrez l'une ou l'autre. La vidéo s'arrête sur quelques questions : répondez pour vérifier votre compréhension, puis continuez. Vos réponses ne sont conservées sur ce site que pour des statistiques anonymes du cours ; elles ne sont jamais notées.</p>
<p>Les vidéos d'une semaine s'ouvrent avec la section de cette semaine. La page de la semaine indique lesquelles regarder avant le cours et lesquelles sont à faire en devoir ; dans une même semaine, vous pouvez les regarder dans l'ordre de votre choix.</p>
<ul><li>Les sous-titres sont activés par défaut ; le bouton CC permet de les désactiver.</li>
<li>Les chapitres (bouton signet) mènent à chaque étape.</li>
<li>Une coche apparaît à côté d'une vidéo dès que vous l'avez ouverte.</li>
<li>Dans les vidéos sur SpaceCDF, les onglets du satellite (Modes, Électrique, Données et d'autres) apparaissent une fois le satellite sélectionné. Si une vidéo ouvre un onglet que vous ne voyez pas, utilisez le bouton « onglets non proposés ici » : il indique où se trouve l'onglet et l'y ouvre.</li></ul>"""

VIDEO_HELP_EN = """<p>Each video comes in English and in French: open either one. The video pauses at a few questions: answer them to check your understanding, then carry on. At the end, press <strong>Submit</strong>: that marks the video as done and unlocks the next video or handout. Your answers are kept on this site only for that and for anonymous course statistics; they are never graded.</p>
<p>All videos are listed from the start so you can see what is coming. They open one after the other, in the order of the course; you can go at your own pace.</p>
<ul><li>Captions are on by default; use the CC button to turn them off.</li>
<li>Chapters (the bookmark button) jump to each step.</li>
<li>The video follows the course language: switch the site to French for the French version.</li>
<li>In the SpaceCDF videos, the tabs for the spacecraft (Modes, Electrical, Data and others) appear once the spacecraft is selected. If a video opens a tab you cannot see, use the button "tabs not offered here": it says where the tab lives and opens it there.</li></ul>"""

VIDEO_HELP_FR = """<p>Chaque vidéo existe en anglais et en français : ouvrez l'une ou l'autre. La vidéo s'arrête sur quelques questions : répondez pour vérifier votre compréhension, puis continuez. À la fin, appuyez sur <strong>Soumettre</strong> : la vidéo est alors terminée et la vidéo ou le document suivant se débloque. Vos réponses ne sont conservées sur ce site que pour cela et pour des statistiques anonymes du cours ; elles ne sont jamais notées.</p>
<p>Toutes les vidéos sont affichées dès le début pour que vous voyiez la suite. Elles s'ouvrent l'une après l'autre, dans l'ordre du cours ; vous avancez à votre rythme.</p>
<ul><li>Les sous-titres sont activés par défaut ; le bouton CC permet de les désactiver.</li>
<li>Les chapitres (bouton signet) mènent à chaque étape.</li>
<li>La vidéo suit la langue du cours : passez le site en français pour la version française.</li>
<li>Dans les vidéos sur SpaceCDF, les onglets du satellite (Modes, Électrique, Données et d'autres) apparaissent une fois le satellite sélectionné. Si une vidéo ouvre un onglet que vous ne voyez pas, utilisez le bouton « onglets non proposés ici » : il indique où se trouve l'onglet et l'y ouvre.</li></ul>"""

WORKSPACE_EN = """<p>This is your team's space to work together on material you want to share publicly about your mission: a summary of the concept, figures, a short video, lessons learned.</p>
<ul><li>Use the <strong>team room</strong> forum to discuss and to share drafts.</li>
<li>Use the <strong>showcase drafts</strong> wiki to write the pages themselves: start a page with your team's name.</li>
<li>When your team agrees a draft is ready, tell the course team: they publish selected work on the public site.</li></ul>
<p><strong>Do not post graded work, marks, feedback from instructors, or anyone's personal information here.</strong> Share only what your whole team agrees to make public.</p>"""

WORKSPACE_FR = """<p>Voici l'espace où votre équipe travaille ensemble sur ce qu'elle veut partager publiquement à propos de sa mission : un résumé du concept, des figures, une courte vidéo, des leçons apprises.</p>
<ul><li>Utilisez le forum <strong>salle d'équipe</strong> pour discuter et partager des ébauches.</li>
<li>Utilisez le wiki <strong>ébauches de vitrine</strong> pour rédiger les pages elles-mêmes : commencez une page au nom de votre équipe.</li>
<li>Quand votre équipe juge une ébauche prête, prévenez l'équipe pédagogique : elle publie une sélection des travaux sur le site public.</li></ul>
<p><strong>N'y publiez ni travaux notés, ni notes, ni rétroaction des enseignants, ni renseignements personnels.</strong> Ne partagez que ce que toute l'équipe accepte de rendre public.</p>"""



# ── Assignments, rubrics and AI use (assessments.yaml, mse_clo_rubrics.yaml) ─────────────
OUTCOMES = REPO / "design/configs/outcomes"


def _yaml(path: Path):
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _lv(lang: str, n: int, rub: dict) -> str:
    return f"{n} · {rub['levels'][n][lang]}"


def rubric_table(codes: list[str], lang: str, note: str | None = None) -> str:
    """The CLO rubric rows an assessment is marked on, all five levels, target levels marked."""
    rub = _yaml(OUTCOMES / "mse_clo_rubrics.yaml")
    plos = _yaml(OUTCOMES / "orbit_north_outcomes.yaml")["plos"]
    head = ("Criterion (program outcome)" if lang == "en" else "Critère (résultat du programme)")
    cols = "".join(f'<th style="background:{c};color:#222">{esc(_lv(lang, n, rub))}</th>'
                   for n, c in zip(range(1, 6), ("#FFF9C4", "#C8E6C9", "#81D4FA", "#E1BEE7", "#F8BBD0")))
    rows = []
    for code in codes:
        c = rub["clos"][code]
        plo = c["plo"]
        plo_name = plos.get(plo, {}).get(lang, "")
        cells = "".join(
            f'<td style="{"outline:2px solid #8F001A;" if n in (3, 4) else ""}">{esc(c["levels"][n][lang] if lang == "en" else fr(c["levels"][n][lang]))}</td>'
            for n in range(1, 6))
        name = c["name"][lang] if lang == "en" else fr(c["name"][lang])
        desc = c["description"][lang] if lang == "en" else fr(c["description"][lang])
        rows.append(f'<tr><td><strong>{esc(code)} {esc(name)}</strong><br><span class="small">{esc(desc)}</span>'
                    f'<br><span class="small text-muted">→ {esc(plo)} {esc(plo_name)}</span></td>{cells}</tr>')
    tgt = _yaml(OUTCOMES / "orbit_north_outcomes.yaml")["targets"]
    note = f'<p class="small">{esc(note)}</p>' if note else (f'<p class="small">{esc(tgt["GNG3100"][lang] if lang == "en" else fr(tgt["GNG3100"][lang]))} '
            f'{esc(tgt["SYS5186"][lang] if lang == "en" else fr(tgt["SYS5186"][lang]))} '
            + ("Levels 3 and 4 are outlined." if lang == "en" else fr("Les niveaux 3 et 4 sont encadrés."))
            + "</p>")
    return (f'<div style="overflow-x:auto"><table class="table table-bordered small"><thead><tr><th>{esc(head)}</th>{cols}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>' + note)


def _cm_links(ids: list[str], lang: str, label) -> str:
    """Links to course items by idnumber; build_course.php resolves @@CM:id@@ to the URL."""
    out = []
    for i in ids:
        if i.startswith("V-"):
            sb = SB[i]
            t = tr(sb.title, lang)
            out.append(f'<li><a href="@@CM:{i}-{lang.upper()}@@">{esc(t if lang == "en" else fr(t))}</a></li>')
        else:
            out.append(f'<li><a href="@@CM:{i}@@">{esc(label(i, lang))}</a></li>')
    return "<ul>" + "".join(out) + "</ul>" if out else ""


HANDOUT_LABEL = {"W3DOCS-tools": ("Student tool reference", "Référence des outils"),
                 "W3DOCS-training": ("Training day handouts", "Documents des journées de formation"),
                 "W3DOCS-sim": ("Procedure quick reference and peer-review worksheets",
                                "Aide-mémoire des procédures et feuilles d'évaluation par les pairs")}


def assessment_items() -> list[dict]:
    spec = _yaml(Path(__file__).with_name("assessments_intensive_2026.yaml"))
    oc = _yaml(OUTCOMES / "orbit_north_outcomes.yaml")
    rub = _yaml(OUTCOMES / "mse_clo_rubrics.yaml")
    T = {"en": {"week": "Week", "who": "Who", "weight": "Weight", "purpose": "Why", "produce": "What you produce",
                "steps": "How to do it", "help": "Videos and handouts that help", "rubric": "How it is marked",
                "rubric_small": "Marked by the instructors on its own answer key (no program rubric).",
                "ai": "AI use", "plo": "Program outcomes this assessment gives evidence for", "reading": "Reading"},
         "fr": {"week": "Semaine", "who": "Qui", "weight": "Pondération", "purpose": "Pourquoi",
                "produce": "Ce que vous produisez", "steps": "Comment faire", "help": "Vidéos et documents utiles",
                "rubric": "Comment c'est évalué",
                "rubric_small": "Corrigé par l'équipe pédagogique selon son propre corrigé (sans grille du programme).",
                "ai": "Utilisation de l'IA", "plo": "Résultats du programme dont cette évaluation fournit la preuve",
                "reading": "Lecture"}}
    items = []
    # 1. AI use, 2. the rubric map, then one page per assessment
    items.append({"type": "page", "name": ml("Using generative AI: how to declare it", "Utiliser l'IA générative : comment le déclarer"),
                  "content": mlr(spec["ai_declaration"]["en"]
                                 + "<p>Declare AI use in every deliverable, in your logbooks when AI shaped a decision, "
                                   "and in the AI use field of every entry in the team documents library.</p>",
                                 fr(spec["ai_declaration"]["fr"])
                                 + fr("<p>Déclarez l'utilisation de l'IA dans chaque livrable, dans vos journaux de bord quand "
                                      "l'IA a influencé une décision, et dans le champ Utilisation de l'IA de chaque entrée "
                                      "de la bibliothèque des documents d'équipe.</p>")),
                  "files": [], "idnumber": "AI-USE"})
    def map_table(lang):
        h = ("Assessment", "Week", "GNG 3100", "SYS 5186", "Rubric criteria → program outcomes") if lang == "en" else \
            ("Évaluation", "Semaine", "GNG 3100", "SYS 5186", "Critères de la grille → résultats du programme")
        rows = []
        for aid, a in oc["assessments"].items():
            sa = spec["assessments"][aid]
            crit = "; ".join(f'{c} {rub["clos"][c]["name"][lang]} → {rub["clos"][c]["plo"]}' for c in a["rubrics"]) \
                if a.get("large") else (T[lang]["rubric_small"])
            nm = a[lang] if lang == "en" else fr(a[lang])
            rows.append(f'<tr><td><a href="@@CM:ASSESS-{aid}@@">{esc(nm)}</a></td><td>{esc(str(sa["week"]))}</td>'
                        f'<td>{a["weight"]["GNG3100"]} %</td><td>{a["weight"]["SYS5186"]} %</td>'
                        f'<td>{esc(crit if lang == "en" else fr(crit))}</td></tr>')
        intro = ("Every assessment, its weight, and the program rubric criteria the large ones are marked on. "
                 "Each criterion rolls up to a program learning outcome of the Master of Systems Engineering.") if lang == "en" else \
            fr("Chaque évaluation, sa pondération, et les critères de la grille du programme sur lesquels les grandes évaluations "
               "sont notées. Chaque critère se rattache à un résultat d'apprentissage du programme de maîtrise en ingénierie des systèmes.")
        return (p(esc(intro)) + '<div style="overflow-x:auto"><table class="table table-bordered small"><thead><tr>'
                + "".join(f"<th>{esc(x)}</th>" for x in h) + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
    items.append({"type": "page", "name": ml("Assessments and the program rubrics", "Évaluations et grilles du programme"),
                  "content": mlr(map_table("en"), map_table("fr")), "files": [], "idnumber": "RUBRIC-MAP"})
    for aid, a in oc["assessments"].items():
        sa = spec["assessments"][aid]
        def page(lang):
            t = T[lang]
            f_ = (lambda x: x) if lang == "en" else fr
            meta = (f'<p><strong>{t["week"]}</strong> {esc(str(sa["week"]))} · <strong>{t["who"]}</strong> {esc(f_(sa["who"][lang]))}'
                    f' · <strong>{t["weight"]}</strong> GNG 3100 {a["weight"]["GNG3100"]} %, SYS 5186 {a["weight"]["SYS5186"]} %</p>')
            body = (meta + f"<h4>{t['purpose']}</h4>" + p(esc(f_(sa["purpose"][lang])))
                    + f"<h4>{t['produce']}</h4>" + p(esc(f_(sa["produce"][lang])))
                    + f"<h4>{t['steps']}</h4><ol>" + "".join(f"<li>{esc(f_(st[lang]))}</li>" for st in sa["steps"]) + "</ol>")
            help_ = _cm_links(list(sa.get("videos") or []) + list(sa.get("handouts") or []), lang,
                              lambda i, l: HANDOUT_LABEL[i][0 if l == "en" else 1])
            if help_:
                body += f"<h4>{t['help']}</h4>" + help_
            if sa.get("reading"):
                body += f"<h4>{t['reading']}</h4>" + p(esc(f_(sa["reading"][lang])))
            body += f"<h4>{t['rubric']}</h4>"
            if a.get("large"):
                plo = sorted({rub["clos"][c]["plo"] for c in a["rubrics"]})
                body += p(f"<strong>{t['plo']}</strong>: " + esc(", ".join(plo))) + rubric_table(a["rubrics"], lang)
            else:
                body += p(esc(t["rubric_small"]))
            body += f"<h4>{t['ai']}</h4>" + (spec["ai_declaration"][lang] if lang == "en" else fr(spec["ai_declaration"][lang]))
            body += spec["submit"][lang] if lang == "en" else fr(spec["submit"][lang])
            return body
        items.append({"type": "page", "name": ml(f"{aid} · {a['en']}", f"{aid} · {a['fr']}"),
                      "content": mlr(page("en"), page("fr")), "files": [], "idnumber": f"ASSESS-{aid}"})
    return items


# ── The project space (shared by every team) ─────────────────────────────────────────────
PROJECT_EN = """<p>One space for all the teams to share and work on what the mission produces: the documents SpaceCDF and the C2O tools export, the decisions your team takes, and drafts for the public site. Everyone can read everything; each team edits its own entries.</p>
<ul><li><strong>Team documents and decisions</strong>: add an entry for each document or decision. Upload the file exported from SpaceCDF or the C2O tools, say what it is and what was decided, and fill in <strong>AI use</strong> (write "none" if none was used).</li>
<li><strong>Team room</strong>: discuss, ask the other teams, share work in progress.</li>
<li><strong>Project wiki</strong>: write together, one page per team (start from the first page and link yours).</li>
<li>When your team agrees an entry can be shown publicly, tick <strong>Ready for the public site</strong>. The course team picks from these for the community site.</li></ul>
<p><strong>Nothing here is graded or submitted.</strong> Graded work goes to Brightspace. Do not post marks, instructor feedback or anyone's personal information.</p>"""
PROJECT_FR = """<p>Un espace commun à toutes les équipes pour partager et travailler ce que produit la mission : les documents qu'exportent SpaceCDF et les outils C2O, les décisions de votre équipe, et les ébauches pour le site public. Tout le monde peut tout lire ; chaque équipe modifie ses propres entrées.</p>
<ul><li><strong>Documents et décisions d'équipe</strong> : ajoutez une entrée pour chaque document ou décision. Déposez le fichier exporté de SpaceCDF ou des outils C2O, dites de quoi il s'agit et ce qui a été décidé, et remplissez <strong>Utilisation de l'IA</strong> (écrivez « aucune » s'il n'y en a pas eu).</li>
<li><strong>Salle d'équipe</strong> : discutez, interrogez les autres équipes, partagez le travail en cours.</li>
<li><strong>Wiki du projet</strong> : rédigez ensemble, une page par équipe (partez de la première page et ajoutez un lien vers la vôtre).</li>
<li>Quand votre équipe accepte qu'une entrée soit montrée publiquement, cochez <strong>Prête pour le site public</strong>. L'équipe pédagogique choisit parmi celles-ci pour le site communautaire.</li></ul>
<p><strong>Rien ici n'est noté ni remis.</strong> Les travaux notés vont dans Brightspace. N'y publiez ni notes, ni rétroaction des enseignants, ni renseignements personnels.</p>"""

KINDS = ["Decision record · Fiche de décision", "Trade study · Étude de compromis",
         "Review data pack · Dossier de revue", "Requirements · Exigences", "Budgets · Bilans",
         "Interface document (ICD) · Document d'interface (DCI)", "Concept of operations · Concept d'opérations",
         "Risk register · Registre des risques", "Licensing · Licences",
         "Operations record (pass plan, anomaly ticket, handover) · Trace d'exploitation (plan de passage, fiche d'anomalie, passation)",
         "Draft for the public site · Ébauche pour le site public", "Other · Autre"]
SOURCES = ["SpaceCDF export · Export SpaceCDF", "C2O mission control (MCS, planner) · Contrôle de mission C2O (MCS, planificateur)",
           "Simulator or logbook · Simulateur ou journal de bord", "Made outside the tools · Fait hors des outils"]


def project_items() -> list[dict]:
    return [
        {"type": "page", "name": ml("How the project space works", "Fonctionnement de l'espace projet"),
         "content": mlh(PROJECT_EN, fr(PROJECT_FR)), "files": [], "idnumber": "WS-HELP"},
        {"type": "data", "name": ml("Team documents and decisions", "Documents et décisions d'équipe"),
         "intro": mlh(p(esc("Every team's documents and decisions, with the files from SpaceCDF and the C2O tools. "
                             "Fill in AI use for every entry.")),
                      p(esc(fr("Les documents et décisions de toutes les équipes, avec les fichiers de SpaceCDF et des "
                               "outils C2O. Remplissez Utilisation de l'IA pour chaque entrée.")))),
         "idnumber": "WS-DOCS",
         "fields": [
             {"type": "text", "name": "Team · Équipe", "description": "Your team's name · Le nom de votre équipe", "required": True},
             {"type": "text", "name": "Title · Titre", "description": "What the entry is · Ce qu'est l'entrée", "required": True},
             {"type": "menu", "name": "Kind · Type", "description": "Kind of document · Type de document", "required": True,
              "options": KINDS},
             {"type": "menu", "name": "Made with · Produit avec", "description": "Where it came from · D'où il vient",
              "required": False, "options": SOURCES},
             {"type": "file", "name": "File · Fichier", "description": "The exported or written file · Le fichier exporté ou rédigé",
              "required": False},
             {"type": "textarea", "name": "Summary or decision · Résumé ou décision",
              "description": "What it says; for a decision: the options, the choice and why · Ce qu'il dit ; pour une décision : les options, le choix et pourquoi",
              "required": True},
             {"type": "textarea", "name": "AI use · Utilisation de l'IA",
              "description": "Tools, for what, how you checked, what stayed yours; or 'none' · Outils, pour quoi, comment vous avez vérifié, ce qui reste à vous ; ou « aucune »",
              "required": True},
             {"type": "menu", "name": "Status · État", "description": "Draft, for team review or final · Ébauche, à revoir en équipe ou final",
              "required": False, "options": ["Draft · Ébauche", "For team review · À revoir en équipe", "Final · Final"]},
             {"type": "checkbox", "name": "Ready for the public site · Prête pour le site public",
              "description": "The whole team agrees it can be shown publicly · Toute l'équipe accepte qu'elle soit montrée publiquement",
              "required": False, "options": ["Yes · Oui"]},
         ]},
        {"type": "forum", "name": ml("Team room", "Salle d'équipe"),
         "intro": mlh(p(esc("Discuss, ask the other teams, share work in progress.")),
                      p(esc(fr("Discutez, interrogez les autres équipes, partagez le travail en cours.")))),
         "idnumber": "WS-FORUM"},
        {"type": "wiki", "name": ml("Project wiki", "Wiki du projet"),
         "intro": mlh(p(esc("One page per team: start from the first page and add a link to your team's page.")),
                      p(esc(fr("Une page par équipe : partez de la première page et ajoutez un lien vers celle de votre équipe.")))),
         "firstpage": "Teams / Équipes", "idnumber": "WS-WIKI"},
    ]


# ── The winter 2027 term, built from WP1's schedule (c2o_schedule.py) ─────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent))
import c2o_schedule as CS  # noqa: E402

ALLOWED_TYPES = {"page", "h5pactivity", "data", "forum", "wiki"}    # nothing that takes a grade or a submission


def front_matter(text: str) -> dict:
    import yaml
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            return yaml.safe_load(text[4:end]) or {}
    return {}


def md_html(text: str, anchor: str | None = None) -> str:
    """Markdown from WP1 to HTML. With an anchor, only that heading's section."""
    import re
    import markdown
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            text = text[end + 4:]
    if anchor:
        lines, keep, level = text.splitlines(), [], None
        for ln in lines:
            m = re.match(r"^(#+)\s+(.*?)\s*(\{#([\w-]+)\})?\s*$", ln)
            if m:
                slug = m.group(4) or re.sub(r"[^a-z0-9]+", "-", m.group(2).lower()).strip("-")
                if level is not None and len(m.group(1)) <= level:
                    break
                if level is None and slug == anchor:
                    level = len(m.group(1))
            if level is not None:
                keep.append(ln)
        if not keep:
            raise ValueError(f"no heading #{anchor}")
        text = "\n".join(keep)
    return markdown.markdown(text, extensions=["tables", "sane_lists", "attr_list"])


def _vtitle(S, vid: str, lang: str) -> str:
    sb = SB.get(vid)
    if sb is not None:
        t = tr(sb.title, lang)
        return t if lang == "en" else fr(t)
    t = S.video_title(vid) or {}
    return t.get(lang) or t.get("en") or vid


def video_ready(vid: str, lang: str) -> bool:
    sb = SB.get(vid)
    if sb is None:
        return False
    try:
        check_package(VIDEOS / sb.slug / f"{sb.slug}.{lang}.h5p", lang)
        return True
    except ValueError:
        return False


def _vlink(S, vid: str, lang: str) -> str:
    t = esc(_vtitle(S, vid, lang))
    if not video_ready(vid, lang):
        soon = " (in preparation)" if lang == "en" else " (en préparation)"
        return t + soon
    return f'<a href="@@CM:{vid}-{lang.upper()}@@">{t}</a>'


DOWNLOADS = {
    ".pdf": ("PDF", "le PDF",
             "Save the file to your computer and open it in a PDF reader that fills forms (Adobe Acrobat Reader, "
             "or Preview on a Mac). Fill it in, save it, then upload it to Brightspace.",
             "Enregistrez le fichier sur votre ordinateur et ouvrez-le dans un lecteur PDF qui remplit les formulaires "
             "(Adobe Acrobat Reader, ou Aperçu sur Mac). Remplissez-le, enregistrez-le, puis déposez-le dans Brightspace."),
    ".pptx": ("slide template", "le gabarit de diapositives",
              "Open it in PowerPoint, Keynote or LibreOffice Impress, replace the guidance on each slide with your own "
              "content, then export to PDF for Brightspace.",
              "Ouvrez-le dans PowerPoint, Keynote ou LibreOffice Impress, remplacez les indications de chaque "
              "diapositive par votre contenu, puis exportez en PDF pour Brightspace."),
    ".docx": ("template", "le gabarit",
              "Open it in a word processor, fill it in, then export to PDF for Brightspace.",
              "Ouvrez-le dans un traitement de texte, remplissez-le, puis exportez en PDF pour Brightspace."),
}


def material_item(S, m: dict, sec_open: int) -> dict | None:
    mid, title, f = m["id"], m["title"], str(m.get("file") or "")
    idn = f"MAT-{mid}"
    item = {"type": "page", "name": ml(title["en"], title["fr"]), "files": [], "idnumber": idn,
            "material": mid}
    rel = CS.epoch(m["release_at"]) if m.get("release_at") else sec_open
    if rel > sec_open:
        item["available_from"] = rel
    if not f or " " in f.split("#")[0].strip():                 # a pointer, e.g. to Book 2 chapters
        where = f[f.find("(") + 1:f.rfind(")")] if "(" in f else ""
        en = p(esc(f"{title['en']}. Use the cards in Book 2, Spacecraft Mission Operations"
                   + (f" ({where})" if where else "") + ", in the Textbooks section."))
        where_fr = where.replace("Book 2", "Livre 2").replace("chapter", "chapitre")
        fr_ = p(esc(f"{title['fr']}. Utilisez les fiches du livre 2, Exploitation des missions spatiales"
                    + (f" ({where_fr})" if where_fr else "") + ", dans la section Manuels."))
        item["content"] = mlh(en, fr_)
        return item
    ext = Path(f.split("#")[0]).suffix.lower()
    if ext in DOWNLOADS:                                          # a file to download (fillable PDF, slide template)
        paths = {lang: S.material_paths(m, lang) for lang in ("en", "fr")}
        for lang, pth in paths.items():
            if pth is None:
                missing(f"{idn} ({lang}): {S.dir / f.replace('{lang}', lang)} not written yet")
        if not all(paths.values()):
            return None
        stem = Path(f.split("#")[0]).name.split(".")[0]
        for lang, pth in paths.items():
            item["files"].append({"name": f"ON27_{stem}_{lang.upper()}{ext}", "path": str(pth)})
        kind_en, kind_fr, note_en, note_fr = DOWNLOADS[ext]
        a_en = f'<a href="@@PLUGINFILE@@/{item["files"][0]["name"]}">{esc(f"Download the {kind_en} (English)")}</a>'
        a_fr = f'<a href="@@PLUGINFILE@@/{item["files"][1]["name"]}">{esc(f"Télécharger {kind_fr} (français)")}</a>'
        item["content"] = mlh(p(a_en) + p(esc(note_en)), p(a_fr) + p(esc(fr(note_fr))))
        return item
    anchor = f.split("#")[1] if "#" in f else None
    levels = [("ug", "GNG 3100", "GNG 3100"), ("grad", "SYS 5186", "SYS 5186")] if "{level}" in f else [(None, "", "")]
    html_ = {"en": "", "fr": ""}
    for lv, head_en, head_fr in levels:
        for lang in ("en", "fr"):
            built = (m.get("built") or {}).get("md")
            pth = S.dir / built.replace("{lang}", lang) if built and not lv else None
            if pth is None or not pth.exists():              # WP1's built Markdown has the dates filled in
                pth = S.material_paths(m, lang, lv)
            if pth is None:
                missing(f"{idn} ({lang}{', ' + lv if lv else ''}): "
                        f"{S.dir / f.split('#')[0].replace('{lang}', lang).replace('{level}', lv or '')} not written yet")
                return None
            try:
                body = md_html(pth.read_text(encoding="utf-8"), anchor)
            except ValueError as e:
                missing(f"{idn} ({lang}): {pth} {e}")
                return None
            if lv:
                body = f"<h3>{esc(head_en if lang == 'en' else head_fr)}</h3>" + body
            html_[lang] += body
    for kind, label_en, label_fr in (("pdf", "PDF", "PDF"), ("docx", "Word", "Word")):
        rel = (m.get("built") or {}).get(kind)
        if not rel:
            continue
        for lang in ("en", "fr"):
            src = S.dir / rel.replace("{lang}", lang)
            if not src.exists():
                missing(f"{idn} ({lang}): {src} not built yet (WP1 build)")
                continue
            name = f"ON27_{src.stem}_{lang.upper()}.{kind}"
            item["files"].append({"name": name, "path": str(src)})
            lab = (f"Download as {label_en}" if lang == "en" else f"Télécharger en {label_fr}")
            html_[lang] = f'<p><a href="@@PLUGINFILE@@/{name}">{esc(lab)}</a></p>' + html_[lang]
    item["content"] = mlr(html_["en"], html_["fr"])
    return item


def _due_line(h: dict, lang: str) -> str:
    return CS.fmt_when(h["due"], lang)


def week_summary(S, wk) -> str:
    def block(lang):
        L = lang
        d = wk.class_start.date()
        t0, t1 = CS.fmt_time(wk.class_start, L), CS.fmt_time(wk.class_end, L)
        if L == "en":
            head = f"Class on {CS.fmt_day(d, 'en')}, {t0} to {t1}."
        else:
            head = f"Cours le {CS.fmt_day(d, 'fr')}, de {t0} à {t1}."
        out = p(f"<strong>{esc(head)}</strong>") + p(esc(wk.theme[L]))
        v = wk.raw.get("videos") or {}
        mins = S.raw.get("video_minutes") or {}

        def vline(x):
            m = (mins.get(x) or {}).get("min")
            return f"<li>{_vlink(S, x, L)}" + (f" ({m} min)" if m else "") + "</li>"
        required = list(v.get("required") or [])
        one = v.get("required_one_of") or None
        reading = wk.raw.get("required_reading") or []
        total = v.get("required_minutes") or 0
        shown = set(required) | set(one["videos"] if one else [])
        optional = [x for x in S.expand(list(v.get("before_class") or []) + list(v.get("in_class") or [])) if x not in shown]
        if "required" not in v:                      # a schedule written before the required/optional split
            required, optional = S.expand(list(v.get("before_class") or [])), S.expand(list(v.get("in_class") or []))
        if L == "en":
            head_req = (f"Required before class (about {total} minutes of video)" if total else "Required before class")
        else:
            head_req = fr(f"Obligatoire avant le cours (environ {total} minutes de vidéo)" if total else "Obligatoire avant le cours")
        out += p(f"<strong>{esc(head_req)}</strong>") + "<ul>"
        out += "".join(vline(x) for x in required)
        if one:
            lab = one["label"][L] if L == "en" else fr(one["label"][L])
            m = max((mins.get(x) or {}).get("min", 0) for x in one["videos"])
            sep = ": " if L == "en" else fr(" : ")
            out += f"<li>{esc(lab)}" + (f" ({m} min)" if m else "") + sep + " · ".join(_vlink(S, x, L) for x in one["videos"]) + "</li>"
        out += "".join(f"<li>{esc(r[L] if L == 'en' else fr(r[L]))}</li>" for r in reading)
        if not (required or one or reading):
            out += f"<li>{esc('Nothing this week.' if L == 'en' else 'Rien cette semaine.')}</li>"
        out += "</ul>"
        opt = wk.raw.get("optional_resources") or {}
        opt_read, opt_links = opt.get("reading") or [], opt.get("links") or []
        if optional or opt_read or opt_links:
            out += p(f"<strong>{esc('Optional resources' if L == 'en' else 'Ressources facultatives')}</strong> "
                     + esc("(for more depth; nothing is marked on these)" if L == "en" else fr("(pour approfondir ; rien n'est noté sur ces éléments)")))
            out += "<ul>" + "".join(vline(x) for x in optional)
            out += "".join(f"<li>{esc(r[L] if L == 'en' else fr(r[L]))}</li>" for r in opt_read)
            out += "".join(f'<li><a href="{esc(x["url"])}">{esc(x["title"][L] if L == "en" else fr(x["title"][L]))}</a></li>' for x in opt_links)
            out += "</ul>"
        if wk.homework:
            out += p(esc("Homework after this class (Brightspace, unless it says nothing to upload):" if L == "en"
                         else fr("Devoirs après ce cours (Brightspace, sauf mention « rien à déposer ») :")))
            lis = []
            for h in wk.homework:
                t = esc(h["title"][L])
                page = ASSESS_PAGE_OF_HW.get(h["id"])
                if page:
                    t = f'<a href="@@CM:ASSESS-{page}@@">{t}</a>'
                due = ("due " if L == "en" else fr("échéance : ")) + esc(_due_line(h, L))
                lis.append(f"<li>{t}, {due}</li>")
            out += "<ul>" + "".join(lis) + "</ul>"
        nc = wk.notice.get("no_class_next_monday")
        if nc:
            dd = CS.fmt_day(CS.date.fromisoformat(str(nc["date"])), L)
            out += p(esc((f"No class on {dd}: {nc['reason']['en']}." if L == "en"
                          else f"Pas de cours le {dd} : {nc['reason']['fr']}.")))
        for r in wk.reading:
            out += p(esc(("Reading: " if L == "en" else "Lecture : ") + r[L]))
        return out
    return mlh(block("en"), block("fr"))


def notice_record(S, wk, nxt) -> dict:
    n = wk.n
    paths = {lang: S.notice_path(wk, lang) for lang in ("en", "fr")}
    standin = not all(pth.exists() for pth in paths.values())
    if standin:
        missing(f"notice week {n}: {', '.join(str(x) for x in paths.values() if not x.exists())} not written yet "
                "(a stand-in made from schedule.yaml is used)")
        body = {lang: standin_notice(S, wk, nxt, lang) for lang in ("en", "fr")}
        subject = f"ORBIT NORTH · Week {n} notice · Avis de la semaine {n}"
    else:
        body, subj = {}, {}
        for lang, pth in paths.items():
            text = pth.read_text(encoding="utf-8")
            fm = front_matter(text)
            if fm.get("send_at") and CS.epoch(fm["send_at"]) != CS.epoch(wk.notice["send_at"]):
                raise SystemExit(f"{pth}: send_at {fm['send_at']} differs from schedule.yaml ({wk.notice['send_at']})")
            subj[lang] = fm.get("subject") or ""
            body[lang] = md_html(text)
        subject = (" / ".join(x for x in (subj["en"], subj["fr"]) if x)
                   or f"ORBIT NORTH · Week {n} notice · Avis de la semaine {n}")
    message = (f'<div lang="en">{body["en"]}</div><hr>'
               f'<div lang="fr">{body["fr"]}</div>')
    return {"key": f"week{n:02d}", "week": n, "send_at": CS.epoch(wk.notice["send_at"]),
            "send_at_local": wk.notice_at.isoformat(timespec="minutes"),
            "subject": subject[:255],
            "message": message, "standin": standin,
            "sha1": hashlib.sha1(message.encode("utf-8")).hexdigest(),
            "source": {lang: str(pth.relative_to(REPO)) for lang, pth in paths.items()}}


def standin_notice(S, wk, nxt, L) -> str:
    """Made from schedule.yaml when WP1's notice file is missing: today's theme, the homework with
    its deadline, and what happens next. Marked as a stand-in; notices.php refuses it by default."""
    tag = ("[Stand-in made from the schedule: replace with the written notice.]" if L == "en"
           else "[Texte provisoire tiré du calendrier : à remplacer par l'avis rédigé.]")
    out = p(f"<em>{esc(tag)}</em>")
    out += p(f"<strong>{esc('Today in class' if L == 'en' else 'Aujourd’hui en classe')}</strong>") + p(esc(wk.theme[L]))
    out += p(f"<strong>{esc('Homework' if L == 'en' else 'Devoirs')}</strong>")
    lis = []
    for h in wk.homework:
        sub = h.get("submit") or {}
        line = f"{h['title'][L]}, " + ("due " if L == "en" else "échéance : ") + _due_line(h, L)
        if sub.get("folder"):
            line += (f" (Brightspace folder “{sub['folder']}”, file {sub['filename']})" if L == "en"
                     else f" (dossier Brightspace « {sub['folder']} », fichier {sub['filename']})")
        lis.append(f"<li>{esc(line)}</li>")
    out += "<ul>" + "".join(lis) + "</ul>" if lis else ""
    out += p(f"<strong>{esc('Next' if L == 'en' else 'Ensuite')}</strong>")
    nc = wk.notice.get("no_class_next_monday")
    if nc:
        dd = CS.fmt_day(CS.date.fromisoformat(str(nc["date"])), L)
        out += p(esc(f"No class on {dd} ({nc['reason'][L]})." if L == "en" else f"Pas de cours le {dd} ({nc['reason'][L]})."))
    if nxt is not None:
        dd = CS.fmt_day(nxt.class_start.date(), L)
        out += p(esc((f"Next class, {dd}: " if L == "en" else f"Prochain cours, {dd} : ") + nxt.theme[L]))
    else:
        due = S.raw.get("portfolio_due")
        if due:
            out += p(esc(("The portfolio is due " if L == "en" else "Le portfolio est dû le ") + CS.fmt_when(due, L) + "."))
    return out


def calendar_page(S) -> dict:
    def table(L):
        h = (("Week", "Class", "What happens", "Homework due") if L == "en"
             else ("Semaine", "Cours", "Au programme", "Devoirs à rendre"))
        rows = []
        for wk in S.weeks:
            due = sorted({_due_line(x, L) for x in wk.homework})
            rows.append(f"<tr><td>{wk.n}</td><td>{esc(CS.fmt_day(wk.class_start.date(), L))}</td>"
                        f"<td>{esc(wk.theme[L])}</td><td>{'<br>'.join(esc(x) for x in due)}</td></tr>")
            nc = wk.notice.get("no_class_next_monday")
            if nc:
                rows.append(f"<tr><td></td><td>{esc(CS.fmt_day(CS.date.fromisoformat(str(nc['date'])), L))}</td>"
                            f"<td colspan=\"2\"><em>{esc(nc['reason'][L])}</em></td></tr>")
        intro = ("Classes are on Mondays, 17:30 to 20:30 (Ottawa time). Homework is due in Brightspace on the "
                 "Thursday after each class at 23:59 unless the assignment page says otherwise. Each week's "
                 "section opens at 20:45 on the evening of the previous class, with that evening's notice.") if L == "en" else \
            ("Les cours ont lieu le lundi, de 17 h 30 à 20 h 30 (heure d'Ottawa). Les devoirs sont à déposer dans "
             "Brightspace le jeudi suivant chaque cours à 23 h 59, sauf indication contraire sur la page du travail. "
             "La section de chaque semaine s'ouvre à 20 h 45 le soir du cours précédent, avec l'avis de ce soir-là.")
        return (p(esc(intro)) + '<div style="overflow-x:auto"><table class="table table-bordered small"><thead><tr>'
                + "".join(f"<th>{esc(x)}</th>" for x in h) + "</tr></thead><tbody>" + "".join(rows)
                + "</tbody></table></div>")
    return {"type": "page", "name": ml("Course calendar, winter 2027", "Calendrier du cours, hiver 2027"),
            "content": mlr(table("en"), table("fr")), "files": [], "idnumber": "CALENDAR"}


ASSESS_PAGE_OF_HW: dict[str, str] = {}


def _fr_tree(x):
    """French typography (non-breaking spaces before : ; ? !, quotes) on every "fr" string of a yaml tree."""
    if isinstance(x, dict):
        return {k: (fr(v) if k == "fr" and isinstance(v, str) and not v.startswith("<") else _fr_tree(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [_fr_tree(v) for v in x]
    return x


def assessment_items_2027(S) -> list[dict]:
    spec = _yaml(Path(__file__).with_name("assessments.yaml"))
    old = spec                                                          # the AI declaration text
    oc = _yaml(OUTCOMES / "orbit_north_outcomes.yaml")
    rub = _yaml(OUTCOMES / "mse_clo_rubrics.yaml")
    hw = {h["id"]: (wk, h) for wk in S.weeks for h in wk.homework}
    mats = {m["id"]: m for wk in S.weeks for m in wk.materials}
    weights = S.raw.get("assessments") or {}
    for pg in spec["pages"]:
        for hid in pg["homework"]:
            if hid not in hw:
                raise SystemExit(f"assessments.yaml page {pg['id']}: homework {hid} is not in schedule.yaml")
            ASSESS_PAGE_OF_HW.setdefault(hid, pg["id"])
    T = {"en": {"meta": "Assessment", "weight": "Weight", "purpose": "Why", "produce": "What you produce",
                "steps": "How to do it", "help": "Templates and videos", "rubric": "How it is marked",
                "rubric_small": "Marked by the instructors against the brief (no program rubric).",
                "ai": "AI use", "plo": "Program outcomes this assessment gives evidence for",
                "differs": "What differs for graduate students", "work": "The work", "level": "Level expected",
                "levels_note": "GNG 3100 work is expected at level 3; SYS 5186 work is expected at level 4. Levels 3 and 4 are outlined.",
                "submit": "Where and when to submit", "cols": ("Deliverable", "Brightspace folder", "File name", "Due"),
                "nothing": "nothing to upload"},
         "fr": {"meta": "Évaluation", "weight": "Pondération", "purpose": "Pourquoi", "produce": "Ce que vous produisez",
                "steps": "Comment faire", "help": "Gabarits et vidéos", "rubric": "Comment c'est évalué",
                "rubric_small": "Évalué par l'équipe pédagogique selon les consignes (sans grille du programme).",
                "ai": "Utilisation de l'IA", "plo": "Résultats du programme dont cette évaluation fournit la preuve",
                "differs": "Ce qui diffère aux cycles supérieurs", "work": "Le travail", "level": "Niveau attendu",
                "levels_note": "Le travail de GNG 3100 est attendu au niveau 3 ; celui de SYS 5186, au niveau 4. Les niveaux 3 et 4 sont encadrés.",
                "submit": "Où et quand remettre", "cols": ("Livrable", "Dossier Brightspace", "Nom du fichier", "Échéance"),
                "nothing": "rien à déposer"}}
    items = [{"type": "page", "name": ml("Using generative AI: how to declare it", "Utiliser l'IA générative : comment le déclarer"),
              "content": mlr(old["ai_declaration"]["en"]
                             + "<p>Declare AI use in every deliverable, in your decision logs when AI shaped a decision, "
                               "and in the AI use field of every entry in the team documents library.</p>",
                             fr(old["ai_declaration"]["fr"])
                             + "<p>Déclarez l'utilisation de l'IA dans chaque livrable, dans vos journaux des décisions "
                               "quand l'IA a influencé une décision, et dans le champ Utilisation de l'IA de chaque entrée "
                               "de la bibliothèque des documents d'équipe.</p>"),
              "files": [], "idnumber": "AI-USE"}]

    def map_table(L):
        h = (("Assessment", "GNG 3100", "SYS 5186", "Pages") if L == "en" else ("Évaluation", "GNG 3100", "SYS 5186", "Pages"))
        rows = []
        for code, a in weights.items():
            if not isinstance(a, dict) or "title" not in a:
                continue
            links = ", ".join(f'<a href="@@CM:ASSESS-{pg["id"]}@@">{esc((pg.get("title") or a["title"])[L])}</a>'
                              for pg in spec["pages"] if pg["assessment"] == code)
            rows.append(f"<tr><td>{code} {esc(a['title'][L])}</td><td>{a['weight']['GNG3100']} %</td>"
                        f"<td>{a['weight']['SYS5186']} %</td><td>{links}</td></tr>")
        intro = ("Every assessment and its weight in each course. The large ones are marked on the rubric of the "
                 "Master of Systems Engineering program, shown on their pages.") if L == "en" else \
            ("Chaque évaluation et sa pondération dans chaque cours. Les grandes évaluations sont notées selon la grille "
             "du programme de maîtrise en ingénierie des systèmes, présentée sur leurs pages.")
        return (p(esc(intro)) + '<div style="overflow-x:auto"><table class="table table-bordered small"><thead><tr>'
                + "".join(f"<th>{esc(x)}</th>" for x in h) + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
    items.append({"type": "page", "name": ml("Assessments and weights", "Évaluations et pondérations"),
                  "content": mlr(map_table("en"), map_table("fr")), "files": [], "idnumber": "RUBRIC-MAP"})

    for pg in spec["pages"]:
        code = pg["assessment"]
        a = weights[code]
        title = pg.get("title") or a["title"]
        oca = oc["assessments"].get(code) or {}

        def page(L, pg=pg, code=code, a=a, oca=oca):
            t = T[L] if L == "en" else {k: (fr(v) if isinstance(v, str) else tuple(fr(x) for x in v)) for k, v in T[L].items()}
            pg = pg if L == "en" else _fr_tree(pg)
            body = (f'<p><strong>{t["meta"]}</strong> {code} · <strong>{t["weight"]}</strong> '
                    f'GNG 3100 {a["weight"]["GNG3100"]} %, SYS 5186 {a["weight"]["SYS5186"]} %</p>')
            body += f"<h4>{t['purpose']}</h4>" + p(esc(pg["purpose"][L]))
            body += f"<h4>{t['produce']}</h4>" + p(esc(pg["produce"][L]))
            body += f"<h4>{t['steps']}</h4><ol>" + "".join(f"<li>{esc(s_[L])}</li>" for s_ in pg["steps"]) + "</ol>"
            links = []
            for mid in pg.get("templates") or []:
                if mid not in mats:
                    raise SystemExit(f"assessments.yaml page {pg['id']}: material {mid} is not in schedule.yaml")
                links.append(f'<li><a href="@@CM:MAT-{mid}@@">{esc(mats[mid]["title"][L])}</a></li>')
            for vid in pg.get("videos") or []:
                links.append(f"<li>{_vlink(S, vid, L)}</li>")
            if links:
                body += f"<h4>{t['help']}</h4><ul>" + "".join(links) + "</ul>"
            d = a.get("differs")
            if d:
                dd = {k: (v[L] if L == "en" else fr(v[L])) for k, v in d.items()}
                adds = "" if dd["adds"] in ("Nothing.", "Rien.") else " " + dd["adds"]
                lv = rub["levels"]
                body += (f"<h4>{t['differs']}</h4>" + '<div style="overflow-x:auto"><table class="table table-bordered small">'
                         f"<thead><tr><th></th><th>GNG 3100</th><th>SYS 5186</th></tr></thead><tbody>"
                         f"<tr><th scope=\"row\">{t['weight']}</th><td>{a['weight']['GNG3100']} %</td><td>{a['weight']['SYS5186']} %</td></tr>"
                         f"<tr><th scope=\"row\">{t['work']}</th><td>{esc(dd['same'])}</td><td>{esc(dd['same'] + adds)}</td></tr>"
                         f"<tr><th scope=\"row\">{t['level']}</th><td>3 · {esc(lv[3][L])}. {esc(dd['l3'])}</td>"
                         f"<td>4 · {esc(lv[4][L])}. {esc(dd['l4'])}</td></tr></tbody></table></div>")
            body += f"<h4>{t['rubric']}</h4>"
            codes = pg.get("rubrics") or list(a.get("rubric_rows") or {}) or oca.get("rubrics") or []
            if oca.get("large") and codes:
                plo = sorted({rub["clos"][c]["plo"] for c in codes})
                body += p(f"<strong>{t['plo']}</strong>: " + esc(", ".join(plo))) + rubric_table(codes, L, t["levels_note"])
            else:
                body += p(esc(t["rubric_small"]))
            body += f"<h4>{t['ai']}</h4>" + (old["ai_declaration"][L] if L == "en" else fr(old["ai_declaration"][L]))
            rows, uploads = [], 0
            for hid in pg["homework"]:
                _, h = hw[hid]
                sub = h.get("submit") or {}
                folder, fname = sub.get("folder"), sub.get("filename")
                uploads += bool(folder)
                rows.append(f"<tr><td>{esc(h['title'][L])}</td><td>{esc(folder or t['nothing'])}</td>"
                            f"<td><code>{esc(fname or '')}</code></td><td>{esc(_due_line(h, L))}</td></tr>")
            body += (f"<h4>{t['submit']}</h4>" + '<div style="overflow-x:auto"><table class="table table-bordered small">'
                     "<thead><tr>" + "".join(f"<th>{esc(x)}</th>" for x in t["cols"]) + "</tr></thead><tbody>"
                     + "".join(rows) + "</tbody></table></div>")
            body += spec["submit"][L] if uploads else spec["no_upload"][L]
            return body
        items.append({"type": "page", "name": ml(f"{code} · {title['en']}", f"{code} · {title['fr']}"),
                      "content": mlr(page("en"), page("fr")), "files": [], "idnumber": f"ASSESS-{pg['id']}"})
    return items


def term_sections(S) -> tuple[list[dict], list[dict]]:
    """The week sections (with their release dates) and the notices."""
    sections, notices = [], []
    for i, wk in enumerate(S.weeks):
        opens = CS.epoch(wk.raw["release"]["opens_at"])
        items: list[dict] = []
        for m in wk.materials:
            it = material_item(S, m, opens)
            if it:
                items.append(it)
        v = wk.raw.get("videos") or {}
        req = list(v.get("required") or []) + list((v.get("required_one_of") or {}).get("videos") or [])
        split = "required" in v                       # required videos first, then the optional ones
        for vid in ([x for x in wk.videos if x in req] + [x for x in wk.videos if x not in req]) if split else wk.videos:
            items += video_items(vid, optional=split and vid not in req)
        d = wk.class_start.date()
        sections.append({
            "name": ml(f"Week {wk.n} · {CS.fmt_day(d, 'en', weekday=False)[:-5]}",
                       f"Semaine {wk.n} · {CS.fmt_day(d, 'fr', weekday=False)[:-5]}"),
            "summary": week_summary(S, wk), "items": items, "week": wk.n,
            "available_from": opens, "available_from_local": wk.opens_at.isoformat(timespec="minutes")})
        notices.append(notice_record(S, wk, S.weeks[i + 1] if i + 1 < len(S.weeks) else None))
    return sections, notices


def apply_unlock_chain(sections: list[dict]) -> None:
    """Videos and handouts open one after the other in course order: each needs the previous
    video finished, in either language. Slides, assignments and references are always open."""
    prev: list[str] = []
    for s in sections:
        pending: list[str] = []
        for it in s["items"]:
            if it["type"] == "h5pactivity":
                if prev:
                    it["after_any"] = list(prev)
                pending.append(it["idnumber"])
                if it.get("lang") == "fr":            # the pair is complete: it is the new "previous"
                    prev, pending = pending, []
            elif str(it.get("idnumber", "")).startswith("W3DOCS-") and prev:
                it["after_any"] = list(prev)


def _references(term: bool) -> list[dict]:
    unit_en, unit_fr = ("week", "semaine") if term else ("day", "journée")
    items = [
        doc_list_item("Book 1 · Concurrent Spacecraft Design", "Livre 1 · Conception concourante d'engins spatiaux",
                      "Open textbook (CC BY 4.0) for the design part of the course: the method, the subsystems, "
                      "integration and reviews.",
                      "Manuel libre (CC BY 4.0) pour la partie conception du cours : la méthode, les sous-systèmes, "
                      "l'intégration et les revues.",
                      [("Concurrent Spacecraft Design (English)", "Conception concourante d'engins spatiaux (français)",
                        PDF / "Concurrent_Spacecraft_Design_OER.pdf", PDF / "Concurrent_Spacecraft_Design_OER_FR.pdf")],
                      "OER"),
        doc_list_item("Book 2 · Spacecraft Mission Operations", "Livre 2 · Exploitation des missions spatiales",
                      "Open textbook (CC BY 4.0) for the operations part of the course: the operations centre, "
                      "voice loops, the mission control system, planning, and every EOSAT-1 card you fly "
                      "(LEOP, commissioning, nominal, contingency, emergency).",
                      "Manuel libre (CC BY 4.0) pour la partie exploitation du cours : le centre d'opérations, "
                      "les boucles vocales, le système de contrôle de mission, la planification, et toutes les "
                      "fiches d'EOSAT-1 que vous exécutez (LEOP, mise en service, nominal, contingence, urgence).",
                      book2_docs(), "OPS-BOOK"),
        doc_list_item("Course workbook", "Cahier d'exercices du cours",
                      "Worked exercises and worksheets for the design and operations parts of the course. Use them to practise; they are not submitted here.",
                      "Exercices et feuilles de travail pour les parties conception et exploitation du cours. Utilisez-les pour vous exercer ; ils ne sont pas remis ici.",
                      [("SpaceCDF course workbook", "Cahier d'exercices SpaceCDF",
                        PDF / "en/SpaceCDF_Workbook.pdf", PDF / "fr/SpaceCDF_Workbook_FR.pdf")], "WORKBOOK"),
    ]
    return [x for x in items if x]


PROJECT_SECTION = lambda: {
    "name": ml("Project space", "Espace projet"),
    "summary": mlh(p(esc("Shared by every team: documents, decisions and drafts for the public site. Nothing here is graded.")),
                   p(esc(fr("Commun à toutes les équipes : documents, décisions et ébauches pour le site public. Rien ici n'est noté.")))),
    "items": project_items()}

ASSIGN_SUMMARY = lambda: mlh(
    p(esc("What each assessment asks for, how to do it, the program rubric it is marked on, the Brightspace folder, "
          "file name and deadline, and how to declare AI use. Everything is submitted on Brightspace, not here.")),
    p(esc(fr("Ce que demande chaque évaluation, comment la faire, la grille du programme qui sert à la noter, le dossier "
             "Brightspace, le nom du fichier et l'échéance, et comment déclarer l'utilisation de l'IA. Tout se remet "
             "dans Brightspace, pas ici."))))


def build_term() -> dict:
    """The 12-week winter 2027 course from WP1's schedule.yaml."""
    S = CS.load()
    assess = assessment_items_2027(S)            # fills ASSESS_PAGE_OF_HW for the week summaries
    weeks, notices = term_sections(S)
    general = [
        {"type": "page", "name": ml("Welcome", "Bienvenue"), "content": mlh(WELCOME_TERM_EN, WELCOME_TERM_FR),
         "files": [], "idnumber": "WELCOME"},
        calendar_page(S),
        {"type": "page", "name": ml("How the videos work", "Fonctionnement des vidéos"),
         "content": mlh(VIDEO_HELP_TERM_EN, VIDEO_HELP_TERM_FR), "files": [], "idnumber": "VIDEO-HELP"},
    ]
    sections = ([{"name": None, "summary": "", "items": general},
                 {"name": ml("Assignments, rubrics and AI use", "Travaux, grilles et utilisation de l'IA"),
                  "summary": ASSIGN_SUMMARY(), "items": assess}]
                + weeks + [PROJECT_SECTION(),
                           {"name": ml("Textbooks, workbook and references", "Manuels, cahier et références"),
                            "summary": "", "items": _references(True)}])
    start = CS.when(S.weeks[0].raw["release"]["opens_at"]).replace(hour=0, minute=0)
    end_src = S.raw.get("portfolio_due") or S.weeks[-1].raw["class"]["end"]
    end = CS.when(end_src).replace(hour=23, minute=59)
    videos = S.all_videos()
    return {
        "layout": "term",
        "schedule": {"file": str(S.path.relative_to(REPO)), "version": str(S.raw.get("version")),
                     "timezone": "America/Toronto"},
        "course": {"fullname": ml("ORBIT NORTH — Space mission design and operations (winter 2027)",
                                  "ORBIT NORTH — Conception et exploitation de missions spatiales (hiver 2027)"),
                   "shortname": "ORBIT-NORTH-W27",
                   "startdate": int(start.timestamp()), "enddate": int(end.timestamp()),
                   "summary": mlh(p(esc("Design a small spacecraft mission as a class, review it at a PDR, then operate one in a simulated mission control room. Bilingual, open material; nothing on this site is graded.")),
                                  p(esc(fr("Concevez en classe une petite mission spatiale, présentez-la à une PDR, puis exploitez-en une dans une salle de contrôle de mission simulée. Matériel bilingue et ouvert ; rien sur ce site n'est noté."))))},
        "sections": sections,
        "notices": notices,
        "videos": videos,
        "missing": list(MISSING),
    }


def build() -> dict:
    if LAYOUT == "term":
        m = build_term()
    else:
        m = build_intensive()
    for s in m["sections"]:
        s["items"] = [it for it in s["items"] if it]
        for it in s["items"]:
            if it["type"] not in ALLOWED_TYPES:
                raise SystemExit(f"{it.get('idnumber')}: type {it['type']} is not allowed on this site")
    ids = [it["idnumber"] for s in m["sections"] for it in s["items"]]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        raise SystemExit(f"duplicate idnumbers: {sorted(dup)}")
    return m


def build_intensive() -> dict:
    """The three-week summer intensive, day by day (the older plan, kept as it was)."""
    general = [
        {"type": "page", "name": ml("Welcome", "Bienvenue"), "content": mlh(WELCOME_EN, fr(WELCOME_FR)),
         "files": [], "idnumber": "WELCOME"},
        {"type": "page", "name": ml("How the videos work", "Fonctionnement des vidéos"),
         "content": mlh(VIDEO_HELP_EN, fr(VIDEO_HELP_FR)), "files": [], "idnumber": "VIDEO-HELP"},
        doc_list_item("Syllabus", "Plan de cours",
                      "The course outline: outcomes, calendar and approach.",
                      "Le plan du cours : résultats d'apprentissage, calendrier et approche.",
                      [("ORBIT NORTH syllabus", "Plan de cours ORBIT NORTH",
                        PDF / "ORBIT_NORTH_Syllabus_EN.pdf", PDF / "ORBIT_NORTH_Syllabus_FR.pdf")], "SYLLABUS"),
    ]
    sections = [{"name": None, "summary": "", "items": general},
                {"name": ml("Assignments, rubrics and AI use", "Travaux, grilles et utilisation de l'IA"),
                 "summary": ASSIGN_SUMMARY(), "items": assessment_items()}]
    for s in SECTIONS:
        sections.append({"name": s["name"], "summary": s["summary"].render(),
                         "items": [x for t in s["items"] for x in expand_all(t)]})
    sections.append(PROJECT_SECTION())
    sections.append({"name": ml("Textbooks, workbook and references", "Manuels, cahier et références"),
                     "summary": "", "items": _references(False)})
    sections = [dict(s, items=[x for x in s["items"] if x]) for s in sections]
    apply_unlock_chain(sections)
    return {
        "layout": "intensive",
        "course": {"fullname": ml("ORBIT NORTH — Space mission design and operations",
                                  "ORBIT NORTH — Conception et exploitation de missions spatiales"),
                   "shortname": "ORBIT-NORTH",
                   "summary": mlh(p(esc("Design a CubeSat mission in a concurrent design facility, then fly one in a simulated mission control room. Bilingual, open material; nothing on this site is graded.")),
                                  p(esc(fr("Concevez une mission CubeSat dans une installation de conception concurrente, puis pilotez-en une dans une salle de contrôle de mission simulée. Matériel bilingue et ouvert ; rien sur ce site n'est noté."))))},
        "sections": sections, "notices": [], "videos": [], "missing": list(MISSING),
    }


SERVER_SCRIPTS = ("build_course.php", "notices.php", "verify_course.php", "c2o_moodle_lib.php")


def bundle(m: dict, dest: Path) -> Path:
    """Everything the server needs in one folder: manifest.json, the PHP scripts and files/
    (paths in the manifest relative to the folder). Files are compared by content, so a rebuilt
    package of the same size is still copied."""
    import shutil
    files = dest / "files"
    files.mkdir(parents=True, exist_ok=True)
    seen: dict[str, str] = {}
    for s in m["sections"]:
        for it in s["items"]:
            for f in it.get("files", []) + ([it["file"]] if it.get("file") else []):
                src = Path(f["path"])
                if seen.setdefault(f["name"], str(src)) != str(src):
                    raise SystemExit(f"two different files named {f['name']}")
                tgt = files / f["name"]
                if not tgt.exists() or tgt.stat().st_size != src.stat().st_size or sha1(tgt) != sha1(src):
                    shutil.copy2(src, tgt)
                f["path"] = f"files/{f['name']}"
    for old in files.iterdir():                       # drop files a previous bundle needed
        if old.name not in seen:
            old.unlink()
    for name in SERVER_SCRIPTS:
        shutil.copy2(Path(__file__).with_name(name), dest / name)
        (dest / name).chmod(0o644)       # the web server's account must be able to read them, whatever the checkout's modes
    out = dest / "manifest.json"
    out.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def summary_text(m: dict) -> str:
    n = sum(len(s["items"]) for s in m["sections"])
    size = sum(Path(f["path"]).stat().st_size for s in m["sections"] for it in s["items"]
               for f in it.get("files", []) + ([it["file"]] if it.get("file") else []) if Path(f["path"]).exists())
    h5p_ = [it for s in m["sections"] for it in s["items"] if it["type"] == "h5pactivity"]
    out = (f"{len(m['sections'])} sections, {n} items ({len(h5p_)} H5P: "
           f"{sum(1 for x in h5p_ if x['lang'] == 'en')} EN, {sum(1 for x in h5p_ if x['lang'] == 'fr')} FR), "
           f"{len(m.get('notices', []))} notices, {size / 1e6:.0f} MB of files")
    if m.get("missing"):
        out += f"\n{len(m['missing'])} missing (left out; see manifest['missing'])"
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Write the course manifest (and optionally a bundle for the server).")
    ap.add_argument("--bundle", help="folder to gather manifest.json, the PHP scripts and every file into")
    ap.add_argument("--allow-missing", action="store_true",
                    help="leave out (and list) videos, handouts and notices that are not built yet")
    ap.add_argument("--out", help="where to write manifest.json (default: next to this script, or $C2O_MANIFEST)")
    a = ap.parse_args()
    if a.allow_missing:
        ALLOW_MISSING = True
    m = build()
    print(summary_text(m))
    if a.bundle:
        out = bundle(m, Path(a.bundle).expanduser().resolve())
        print(f"bundle {out.parent}: copy it to the Moodle server and run build_course.php there")
        sys.exit(0)
    out = Path(a.out or os.environ.get("C2O_MANIFEST", Path(__file__).with_name("manifest.json")))
    out.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {out}")
