#!/usr/bin/env python3
"""French harmonisation for Book 2 (*Exploitation des missions spatiales*): typography and terms.

One script for every French source of the book (agent H, Nov 2026; adapted from review/FR_a_scratch/typo_fr.py):
  fr/chapters/*.md, online/appendix_b_tm_fdir_fr.md (also called by scripts/gen_appendix_b.py --lang fr),
  the fr: values of cards/*.yaml, and the French string literals of build_ops.py (lines marked by FR_LINE_RE).

Typography (European French), outside protected spans (YAML front matter, fenced code, inline code, HTML
comments, image lines, link targets, URLs, maths, {{directives}}):
  - U+00A0 before ":" (lead ruling 1); U+202F before ; ! ? and inside « »
  - U+00A0 between a number and its unit, and before %
  - U+202F as the thousands separator (numbers already written with a space: 65 536)
  - decimal comma for a number followed by a unit or % (28.4 V -> 28,4 V); identifiers, clause and
    section numbers, versions and maths keep their point
  - U+00A0 in clock times (10 h 00); straight double quotes -> « »
Terms (lead rulings; see review/H.md): abort = abandon, routine operations = exploitation courante,
rate-ladder rung/tier = palier, protection-ladder rung = échelon, commissioning = mise en service,
recovery = reprise, card = fiche, console names as Table 4.2a. The term pass is idempotent.

Usage:
  python3 scripts/fr_typo.py              # whole French book (chapters, online App B, cards, build strings)
  python3 scripts/fr_typo.py --check      # report what would change, write nothing (exit 1 if anything)
  python3 scripts/fr_typo.py FILE.md ...  # given Markdown files only
"""
from __future__ import annotations

import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
NNBSP, NBSP = " ", " "
S = "[   ]"

UNITS = (r"kbit/s|Mbit/s|bit/s|tr/min|dB/K|dBHz|dBW|dBi|dBm|dB|GHz|MHz|kHz|Hz|Wh|kW|mW|W|mV|V|mA|A|"
         r"kg|g|km/s|km|cm³|cm|mm|m/s²|m/s|m²|m|nm|µs|ms|min|s|h|bar|N|K|°C|ppm|Mio|Mo|Go|ko|o|ans|jours|%")
PROTECT = re.compile(
    r"(`[^`\n]*`"                       # inline code
    r"|<!--.*?-->"                      # HTML comment
    r"|\$\$.*?\$\$|\$[^$\n]+\$"         # maths
    r"|\{\{[^}]*\}\}"                   # card directives
    r"|\]\([^)\s]*\)"                   # link / image targets
    r"|https?://[^\s)\]]+"              # bare URLs
    r")", re.S)


# ----------------------------------------------------------------------------------------- typography
def typo(t: str) -> str:
    t = re.sub(r'(?<![\w=])"([^"\n]+)"(?!\w)', "« " + r"\1" + " »", t)   # straight quotes -> guillemets
    t = re.sub(r"[   ]([;!?])", NNBSP + r"\1", t)
    t = re.sub(r"[   ]:", NBSP + ":", t)
    t = re.sub("«[   ]*", "«" + NNBSP, t)
    t = re.sub("[   ]*»", NNBSP + "»", t)
    prev = None
    while prev != t:                    # thousands: 65 536, 849 600 042,375
        prev = t
        t = re.sub(r"(?<![\d,.  ])(\d{1,3})[  ](\d{3})(?!\d)", r"\1" + NNBSP + r"\2", t)
        t = re.sub(r"(\d \d{3})[  ](\d{3})(?!\d)", r"\1" + NNBSP + r"\2", t)
    # decimal comma before a unit or %: 28.4 V -> 28,4 V (not 5.8.2, not §9.3, not v1.2, not Rev. 14.1)
    t = re.sub(r"(?<![\w.§/\-])(\d+)\.(\d+)(?=[  ]?(?:" + UNITS + r")(?![\w/]))(?!\.\d)", r"\1,\2", t)
    t = re.sub(r"(\d)[   ]h[   ](\d\d)\b", r"\1" + NBSP + "h" + NBSP + r"\2", t)
    t = re.sub(r"(\d) (" + UNITS + r")(?![\w/])", r"\1" + NBSP + r"\2", t)
    t = t.replace("...", "…")
    return t


# ----------------------------------------------------------------------------------------- terms
def _p(p: str) -> re.Pattern:
    return re.compile(p.replace(" ", S))


TERMS = [
    # abort = abandon; the card box is printed « Abandon — s'applique à chaque étape » (build_ops.py L["fr"]["abort"])
    (r"La case d'interruption", "L'encadré d'abandon"), (r"la case d'interruption", "l'encadré d'abandon"),
    (r"case d'interruption", "encadré d'abandon"), (r"([Ee])ncadré d'interruption", r"\1ncadré d'abandon"),
    (r"critères d'interruption", "critères d'abandon"), (r"règle d'interruption", "règle d'abandon"),
    (r"Interruption de LEOP-005", "Abandon de LEOP-005"), (r"Interruption de la poussée", "Abandon de la poussée"),
    (r"les interruptions de poussée", "les abandons de poussée"),
    (r"les mêmes interruptions et", "les mêmes critères d'abandon et"),
    (r"Une poussée interrompue", "Une poussée abandonnée"), (r"la poussée a été interrompue", "la poussée a été abandonnée"),
    (r"Pendant la poussée, elle s'interrompt si", "Pendant la poussée, elle est abandonnée si"),
    (r"même après une interruption, car une poussée partielle", "même après un abandon, car une poussée partielle"),
    (r"Les interruptions de la fiche sont les interruptions de puissance", "Les critères d'abandon de la fiche sont ceux de puissance"),
    (r"Verrouillages et interruptions", "Verrouillages et abandons"),
    (r"non confirmée ou interrompue", "non confirmée ou abandonnée"), (r"non confirmée, interrompue\)", "non confirmée, abandonnée)"),
    (r"\*\*Terminée ou interrompue\.\*\* Le test de confirmation a été évalué, ou une interruption a mis fin",
     "**Terminée ou abandonnée.** Le test de confirmation a été évalué, ou un abandon a mis fin"),
    (r"\*\*L'interruption s'applique à chaque étape\.\*\*", "**L'abandon s'applique à chaque étape.**"),
    (r"y mettre fin prématurément ou l'interrompre", "y mettre fin prématurément ou l'abandonner"),
    (r"Une attente n'est pas une interruption", "Une attente n'est pas un abandon"),
    (r"interruption \(ABORT\)", "abandon (ABORT)"),
    (r"\| Interrompre \| Finir avec l'état « interrompue » \| « INTERRUPTION :",
     "| Abandonner | Finir avec l'état « abandonnée » | « ABANDON :"),
    (r"règles d'interruption", "règles d'abandon"),
    # Mission Manager = responsable de mission; safe mode = mode survie
    (r"Le chef de mission", "Le responsable de mission"), (r"le chef de mission", "le responsable de mission"),
    (r"; chef de mission informé", "; responsable de mission informé"), (r", chef de mission informé", ", responsable de mission informé"),
    (r"mode de survie au Soleil", "mode survie au Soleil"),
    (r"mise en service \(recette en orbite\)", "mise en service"),
    (r"un bus non recetté", "un bus non mis en service"),
    (r"après détumbling", "après l'amortissement"), (r"le détumbling continue", "l'amortissement continue"),
    (r"Détumbling terminé", "Amortissement terminé"),
    (r"des opérations courantes", "de l'exploitation courante"),
    (r"Rétablissement local \(2 min\)", "Reprise locale (2 min)"),
    (r"le détumbling automatique agit d'abord ; après rétablissement,", "l'amortissement automatique agit d'abord ; après la reprise,"), (r"autorité permanente d'interruption", "autorité permanente d'abandon"),
    # trigger box = encadré de déclenchement
    (r"des cases de déclenchement", "des encadrés de déclenchement"), (r"la case de déclenchement", "l'encadré de déclenchement"),
    (r"la case déclencheur", "l'encadré de déclenchement"), (r"case déclencheur", "encadré de déclenchement"),
    # routine operations = exploitation courante
    (r"Opérations de routine", "Exploitation courante"),
    (r"la reprise des opérations de routine", "la reprise de l'exploitation courante"),
    (r"en opérations de routine", "en exploitation courante"), (r"aux opérations de routine", "à l'exploitation courante"),
    (r"des opérations de routine", "de l'exploitation courante"), (r"Les opérations de routine", "L'exploitation courante"),
    (r"les opérations de routine", "l'exploitation courante"),
    (r"chaque opération de routine", "chaque opération d'exploitation courante"),
    (r"opérations de routine", "exploitation courante"),
    # rate ladder = échelle de débits; load-shed stage = niveau de délestage (palier is the rate tier only)
    (r"échelle des débits", "échelle de débits"),
    (r"([Pp])aliers de délestage", lambda m: ("N" if m.group(1) == "P" else "n") + "iveaux de délestage"),
    (r"([Pp])alier de délestage", lambda m: ("N" if m.group(1) == "P" else "n") + "iveau de délestage"),
    (r"passe à un niveau de délestage", "passe à un niveau de délestage"),
    # commissioning = mise en service
    (r"Clôture de la recette du SCAO", "Clôture de la mise en service du SCAO"),
    (r"met fin à la recette en orbite", "met fin à la mise en service"),
    (r"ordre définitif de la recette en orbite", "ordre définitif de la mise en service"),
    (r"charges de recette en orbite", "charges de mise en service"),
    (r"des équipements en cours de recette", "des équipements en cours de mise en service"),
    (r"la recette de la puissance", "la mise en service de la puissance"),
    (r"à recetter", "à mettre en service"), (r"recettent la puissance", "mettent en service la puissance"),
    (r"Mise en service : recette des équipements", "Mise en service : vérification des équipements"),
    # recovery card titles = « Reprise… » (majority form of the card set)
    (r"Rétablissement après perte de liaison TTC", "Reprise après perte de liaison TTC"),
    (r"Rétablissement après défaillance d'un gyromètre", "Reprise après défaillance d'un gyromètre"),
    # card = fiche
    (r"carte de procédure", "fiche de procédure"), (r"une carte de synthèse", "un encart de synthèse"),
    # console names (Table 4.2a)
    (r"console Systèmes", "console FDIR / Systèmes"),
    (r"console Puissance(?! et thermique)", "console Puissance et thermique"),
    (r"console Dynamique du vol(?! \(SCAO\))", "console Dynamique du vol (SCAO)"),
]
# recovery (noun) = reprise in book prose (chapters); « rétablissement » stays for restoring loads on the cards
RECOVERY = [
    (r"son propre rétablissement", "sa propre reprise"),
    (r"Le rétablissement", "La reprise"), (r"le rétablissement", "la reprise"),
    (r"Un rétablissement", "Une reprise"), (r"un rétablissement", "une reprise"),
    (r"du rétablissement", "de la reprise"), (r"au rétablissement", "à la reprise"),
    (r"de rétablissement", "de reprise"),
    (r"La reprise après un mode survie est autorisé ", "La reprise après un mode survie est autorisée "),
]
# rate-ladder rung written « échelon » by two translators -> palier (only in these chapters, where every
# « échelon » is the rate ladder; Ch 13/17 keep « échelon » for the protection ladder)
RATE_FILES = ("10_", "11_", "12_", "14_", "15_", "16_")
RATE = [
    (r"à l'échelon(?! de charge)", "au palier"), (r"À l'échelon", "Au palier"), (r"de l'échelon", "du palier"),
    (r"l'échelon", "le palier"), (r"L'échelon", "Le palier"), (r"d'échelon", "de palier"),
    (r"cet échelon", "ce palier"), (r"(?<!un )échelons", "paliers"), (r"Échelons", "Paliers"),
    (r"(?<!un )échelon(?! de charge)", "palier"), (r"Échelon", "Palier"),
]
RATE_17 = [(r"l'échelon de débit resélectionné", "le palier de débit resélectionné")]

_TERMS = [(_p(a), b) for a, b in TERMS]
_RECOVERY = [(_p(a), b) for a, b in RECOVERY]
_RATE = [(_p(a), b) for a, b in RATE]
_RATE_17 = [(_p(a), b) for a, b in RATE_17]


def terms(t: str, name: str = "", prose: bool = True) -> str:
    for rx, rep in _TERMS:
        t = rx.sub(rep, t)
    if prose:
        for rx, rep in _RECOVERY:
            t = rx.sub(rep, t)
    if name.startswith(RATE_FILES):
        for rx, rep in _RATE:
            t = rx.sub(rep, t)
    if name.startswith("17_"):
        for rx, rep in _RATE_17:
            t = rx.sub(rep, t)
    return t


def fix_text(t: str, name: str = "", prose: bool = True) -> str:
    """Terms then typography on unprotected text."""
    parts = PROTECT.split(t)
    for j in range(0, len(parts), 2):
        parts[j] = typo(terms(parts[j], name, prose))
    return "".join(parts)


# ----------------------------------------------------------------------------------------- Markdown
def process_markdown(src: str, name: str = "", prose: bool = True) -> str:
    out = []
    lines = src.split("\n")
    in_fm = bool(lines) and lines[0].strip() == "---"
    in_code = False
    for i, line in enumerate(lines):
        if in_fm:
            out.append(line)
            if i > 0 and line.strip() == "---":
                in_fm = False
            continue
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code or line.startswith("![") or line.lstrip().startswith("<!--"):
            out.append(line)
            continue
        out.append(fix_text(line, name, prose))
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- cards (fr: values)
FR_KEY = re.compile(r"^(\s*(?:- )?fr:[ ]?)(.*)$")


def process_card_yaml(src: str) -> str:
    """Apply terms + typography to the fr: values only (plain, quoted and folded scalars)."""
    out = []
    lines = src.split("\n")
    block_indent = None
    for line in lines:
        if block_indent is not None:
            ind = len(line) - len(line.lstrip(" "))
            if line.strip() and ind >= block_indent:
                out.append(line[:ind] + fix_text(line[ind:], prose=False))
                continue
            block_indent = None
        m = FR_KEY.match(line)
        if m:
            head, val = m.group(1), m.group(2)
            if val.strip() in (">-", ">", "|", "|-", ">+", "|+"):
                block_indent = len(head) - len(head.lstrip(" ")) + 1
                out.append(line)
                continue
            if val.startswith("'") and val.endswith("'") and len(val) > 1:
                out.append(head + "'" + fix_text(val[1:-1], prose=False) + "'")
            elif val.startswith('"') and val.endswith('"') and len(val) > 1:
                out.append(head + '"' + fix_text(val[1:-1], prose=False) + '"')
            else:
                out.append(head + fix_text(val, prose=False))
            continue
        out.append(line)
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- build_ops.py literals
def process_build(src: str) -> str:
    """French literals of build_ops.py: the FR dict, SERIES['fr'], PARTS['fr'], L['fr'], and every string in a
    {"en": ..., "fr": ...} pair (the "fr": value only). Changes only text inside the French string literals."""
    out = []
    lines = src.split("\n")
    in_fr_block = False
    for line in lines:
        s = line.strip()
        if re.match(r'^(FR = \{|"fr": \(|"fr": \{|"fr": dict\()', s):
            in_fr_block = True
        elif in_fr_block and re.match(r'^(\}|"en"|[A-Z_]+ = )', s):
            in_fr_block = False

        def _lit(m):
            q, body = m.group(1), m.group(2)
            if "\\" in body or "{" in body and "}" in body and re.search(r"\{[a-z_]", body):
                return m.group(0)      # leave escaped / formatted strings to a person
            return q + fix_text(body, prose=False) + q

        if in_fr_block:
            line = re.sub(r'(")((?:[^"\\]|\\.)*)"', _lit, line)
        else:
            # inline {"en": "...", "fr": "..."} pairs: the fr value only
            line = re.sub(r'("fr":\s*)"((?:[^"\\]|\\.)*)"', lambda m: m.group(1) + '"' + fix_text(m.group(2), prose=False) + '"', line)
        out.append(line)
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- CLI
def targets():
    md = sorted((HERE / "fr" / "chapters").glob("*.md")) + [HERE / "online" / "appendix_b_tm_fdir_fr.md"]
    return md, sorted((HERE / "cards").glob("*.yaml")), HERE / "build_ops.py"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    files = [pathlib.Path(a) for a in argv if not a.startswith("--")]
    jobs = []
    if files:
        jobs = [(p, "md") for p in files]
    else:
        md, cards, build = targets()
        jobs = [(p, "md") for p in md] + [(p, "yaml") for p in cards] + [(build, "py")]
    changed_total = 0
    for p, kind in jobs:
        s = p.read_text(encoding="utf-8")
        n = {"md": lambda x: process_markdown(x, p.name, prose=p.parent.name == "chapters"),
             "yaml": process_card_yaml, "py": process_build}[kind](s)
        if n != s:
            k = sum(1 for a, b in zip(s.split("\n"), n.split("\n")) if a != b)
            changed_total += k
            print(f"{p.relative_to(HERE) if p.is_relative_to(HERE) else p}: {k} lines {'would change' if check else 'changed'}")
            if not check:
                p.write_text(n, encoding="utf-8")
    if check:
        print(f"{changed_total} lines would change")
        return 1 if changed_total else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
