# Appendix A — Reading Primary Sources

Every regulatory statement in this book is tied to a primary source and dated. This appendix tells a reader where each regime publishes its instruments, how to cite them so that a reviewer can find the same text, and how to notice when one changes. It reflects the publication sites as they stood on 1 December 2026; addresses move, and a reader who finds a broken link searches the issuer's site for the document identifier.

## A.1 What counts as a primary source

A primary source is the text that creates or states the obligation, published by the body with the power to make it: a treaty as deposited, a statute or regulation as enacted and consolidated, a regulator's decision or condition of licence, a standard as issued. Guidance from the same body (an application guide, a frequently-asked-questions page) is close to primary for practice but yields to the instrument it explains. Commentary by anyone else (a law firm, a news report, a conference paper, another textbook, including this one) can point to a development but carries no requirement. The rule in this book is simple: no requirement rests on commentary.

## A.2 Where each regime publishes

Table A.1 lists, for each instrument the book cites, the publisher and where the authoritative text is found.

**Table A.1** — Where the instruments used in this book are published, as of 1 December 2026.

| Regime | Publisher | What you find there | How to cite and date it |
|---|---|---|---|
| UN treaties and resolutions | UNOOSA, unoosa.org (Space Law section; documents and resolutions database) | The five treaties, General Assembly resolutions, COPUOS reports, the annual status of treaty parties, the registration form and the national registries page | Treaty name and article; resolution number (e.g. 62/101); document symbol (e.g. A/AC.105/C.2/2025/CRP.9) with its date |
| ITU | itu.int (Radio Regulations publication page; Space Services pages; circular letters) | Radio Regulations (Edition of 2024, free for personal use), the ITU-R handbook on small satellites, filing guidance, circular letters such as CR/420 | Edition and provision number (e.g. RR 2024, No. 9.1; Table 21-4); circular letter number and date |
| Canada, statutes and regulations | Justice Laws website, laws-lois.justice.gc.ca | Consolidated acts (Radiocommunication Act, RSSSA, EIPA) and regulations (SOR/2007-66, SOR/89-202) in English and French, with "current to" dates and amendment history | Short title, chapter or SOR number, section; the "current to" date of the consolidation read |
| Canada, spectrum | ISED Spectrum Management and Telecommunications site (ised-isde.canada.ca) | Client procedures circulars (CPC-2-6-02), conditions of licence (N2), consultations and decisions (SMSE-013-24, SMSE-009-26), fee orders | Document number, issue and date; the page's "date modified" when the document is a web page |
| Canada, remote sensing and export | Global Affairs Canada (international.gc.ca) | RSSSA application guide, Guide to Canada's Export Control List, export and brokering controls handbook | Title, version, date of issue and "date modified" |
| Canada, Parliament | LEGISinfo (parl.ca) and the Library of Parliament | Bills and their stages (Bill C-28), legislative summaries | Bill number, Parliament and session, stage reached and date |
| Canada, launch | Transport Canada (tc.canada.ca; canada.ca news) | Launch application requirements (draft) and policy announcements | Title, version, date; mark drafts as drafts |
| United States | eCFR (ecfr.gov); Federal Register (federalregister.gov); FCC document library (docs.fcc.gov) | ITAR (22 CFR 120–130), EAR (15 CFR 730–774), FCC rules (47 CFR Part 25), FAA rules (14 CFR Part 450), NOAA rules (15 CFR Part 960); orders such as FCC 22-74 | Title, part and section; the eCFR "up to date as of" date; Federal Register volume and page for rules; FCC document number |
| United Kingdom | legislation.gov.uk; Civil Aviation Authority (caa.co.uk) | Space Industry Act 2018, Outer Space Act 1986, CAA licensing guidance (CAP2602) and insurance guidance | Act and section; CAP number and date; for web pages, the date read |
| Debris standards | IADC through UNOOSA; NASA standards site; ESA; ISO | IADC guidelines Rev. 4, NASA-STD-8719.14, ESA requirements and verification guidelines; ISO 24113 (closed) | Document number, revision and date; closed standards as further reading |
| Wassenaar Arrangement | wassenaar.org | Dual-use and munitions lists (the source text of ECL Group 1) | List identifier and date (e.g. WA-LIST (25) 1 Corr.) |

*[Source: SOURCES.md entries for each publisher, checked 2026-12-01]*

## A.3 Dating a statement

A regulatory statement in an engineering document has three dates, and the book records the ones that matter.

1. **The date of the instrument**: when it was made, issued or last amended (SMSE-009-26, April 2026; N2, modified 24 April 2026).
2. **The date it applies from**, which may differ (SMSE-009-26's conditions bind satellites launched two years after publication; FCC 22-74 binds satellites launched after 29 September 2024).
3. **The date you read it**: the "current to" date of a consolidation, or the day you fetched a web page. This book uses "as of 1 December 2026" for the third.

A register entry without the third date cannot be audited. A good habit is to save a PDF of each web page cited in the compliance file on the day it is read.

## A.4 When a source contradicts itself

Official sources sometimes disagree with each other. ISED's debris decision carries the number SMSE-009-26 on its own page, while CPC-2-6-02 Issue 7 cites it as SMSE-005-26; the decision page header says April 2026 and its metadata says 23 June 2026. The UN's 2025 overview of national frameworks still names the UK Space Agency as the UK regulator, years after the Civil Aviation Authority took over. This book cites the instrument's own text for its identity (number, date), notes the discrepancy where it could mislead, computes with both values where a date depends on it (as Chapter 12 does for D19), and never picks one without saying so.

## A.5 Tracking changes

Rules change during a project, and a spacecraft that takes three years to build will meet at least one change. Four practices keep a compliance file current.

- **Subscribe where the issuer allows it.** ISED, Global Affairs Canada and the Federal Register publish notices of consultations and decisions; the eCFR shows recent changes by part.
- **Re-read the register at every review.** Each register entry carries the date it was last checked. At every design review, entries older than twelve months are re-checked against the source. The calendar script of Chapter 14 flags rules whose "as of" date is older than a set age.
- **Watch consultations as well as decisions.** A consultation shows what may change and when; SMSE-013-24 gave a year's notice of the five-year rule.
- **Record the effect of each change.** When a rule changes, the register records what it changes in the design or the plan, or that it changes nothing, so the next reviewer does not have to work it out again.
