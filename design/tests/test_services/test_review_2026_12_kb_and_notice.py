"""Knowledge-base status, hidden records, export flags and the shared legal notice
(owner rulings 2 and 7 of 15 December 2026; findings K-03 to K-17, E-01, E-04 to E-07 of 15e)."""
from __future__ import annotations

import asyncio
import io

import pytest

from spacecdf_common.legal_notice import (LEGAL_NOTICE_EN, LEGAL_NOTICE_FR, MARKER_CLOSE, MARKER_OPEN,
                                          legal_notice, legal_notice_block, with_markers)
from spacecdf_kb import status
from spacecdf_kb.loader import KnowledgeBase

HIDDEN = {"eps-stras-eps-nxt", "eps-nanoavionics-eps", "bat-gom-nanopow-p31u", "bat-gom-nanopow-bp8",
          "dep-exolaunch-exa", "gps-skyfox-picostar", "txrx-kongsberg-sdp-ka", "txrx-thales-xlink"}


@pytest.fixture(scope="module")
def kb():
    k = KnowledgeBase()
    k.load()
    return k


@pytest.fixture(scope="module")
def everything(kb):
    return {r["id"]: r for r in kb.search_components(include_hidden=True)}


# --- verified status ---------------------------------------------------------------------------

def test_verified_is_derived_from_the_presence_of_a_source(everything):
    assert len(everything) == 251
    for rid, r in everything.items():
        has = bool(r.get("sources"))
        if not has:
            assert r["verified"] is False and r["verification"]["status"] == "unverified", rid
        if r["verified"]:
            assert has and not r.get("review") and not r.get("name_unconfirmed"), rid
        assert set(r["verification"]["reason"]) == {"en", "fr"}, rid
    assert everything["st-cubespace-cubestar"]["verified"] is True
    assert everything["rw-blue-canyon-rwp050"]["verified"] is False
    assert "no source" in everything["rw-blue-canyon-rwp050"]["verification"]["reason"]["en"]
    assert "aucune source" in everything["rw-blue-canyon-rwp050"]["verification"]["reason"]["fr"]


def test_a_sourced_record_with_an_open_review_is_unverified(everything):
    a3200 = everything["obc-gom-nanomind-a3200"]
    assert a3200["sources"] and a3200["verified"] is False
    assert "to be confirmed" in a3200["verification"]["reason"]["en"]
    assert status.verification({"sources": ["x"], "review": {"status": "closed"}})["verified"] is True


def test_the_yaml_files_are_not_changed_by_annotation(kb):
    raw = next(c for c in kb._components["star_trackers"] if c["id"] == "st-bct-nst")
    assert "verified" not in raw and "export" not in raw and "hidden" not in raw


# --- hidden records ------------------------------------------------------------------------------

def test_invented_names_are_hidden_by_default_and_kept_in_the_files(kb, everything, monkeypatch):
    monkeypatch.delenv(status.SHOW_HIDDEN_ENV, raising=False)
    visible = {r["id"] for r in kb.search_components()}
    assert HIDDEN.isdisjoint(visible) and len(visible) == 251 - len(HIDDEN)
    assert HIDDEN <= set(everything)
    assert {rid for rid, r in everything.items() if r["hidden"]} == HIDDEN
    for rid in HIDDEN:
        rec = kb.get_component(None, rid)           # a stored study still resolves the id
        assert rec is not None and rec["hidden"] and not rec["verified"]


def test_the_flag_shows_hidden_records(kb, monkeypatch):
    monkeypatch.setenv(status.SHOW_HIDDEN_ENV, "1")
    assert HIDDEN <= {r["id"] for r in kb.search_components()}
    monkeypatch.setenv(status.SHOW_HIDDEN_ENV, "0")
    assert HIDDEN.isdisjoint({r["id"] for r in kb.search_components()})
    assert HIDDEN <= {r["id"] for r in kb.search_components(include_hidden=True)}


def test_rule_index_resolves_a_hidden_part():
    from spacecdf_server.services.rule_inputs import kb_component
    assert kb_component({"kb_component_id": "bat-gom-nanopow-bp8"})["id"] == "bat-gom-nanopow-bp8"


def test_kb_list_api_hides_and_marks(monkeypatch):
    from spacecdf_server.routers.kb import list_components
    monkeypatch.delenv(status.SHOW_HIDDEN_ENV, raising=False)
    shown = asyncio.run(list_components("eps_boards", source="yaml"))
    ids = {c["id"] for c in shown}
    assert "eps-stras-eps-nxt" not in ids and "eps-gom-nanopow-p60" in ids
    assert all("verified" in c and "completeness" in c for c in shown)
    allrec = asyncio.run(list_components("eps_boards", include_hidden=True, source="yaml"))
    assert "eps-stras-eps-nxt" in {c["id"] for c in allrec}


# --- corrected records -----------------------------------------------------------------------------

def test_corrected_records(everything):
    assert everything["st-hyperion-sagitta"]["manufacturer"] == "arcsec"
    assert everything["st-hyperion-sagitta"]["performance"]["accuracy_arcsec"] == 20.0   # number not changed
    rod = everything["mtq-cubespace-cubetorquer"]
    assert "PC/104" not in rod["interfaces"] and "form_factor" not in rod and rod.get("review")
    txs = everything["txr-isis-txs"]
    assert txs["performance"]["frequency_range_mhz"] == [2200, 2290] and txs["mass_kg"] == 0.132
    assert 2200 <= txs["performance"]["frequency_mhz"] <= 2290 and txs["sources"] and txs["verified"]
    r3 = everything["thr-enpulsion-nano-r3"]
    assert r3["interfaces"] == ["RS422", "RS485"] and r3["mass_kg"] == 1.28 and r3["sources"]
    assert everything["thr-enpulsion-nano"]["superseded_by"] == "thr-enpulsion-nano-r3"
    for rid in ("thr-thrustme-npt30-1u", "thr-thrustme-npt30-1-5u"):
        assert everything[rid]["interfaces"] == ["I2C", "CAN"]
        assert everything[rid]["performance"]["supply_voltage_v"] == [12, 28]
    for rid in ("thr-busek-bit3", "thr-phasefour-maxwell"):
        assert everything[rid]["category"] == "thruster"
    for size in ("small", "medium", "large"):
        assert everything[f"rw-cubew-{size}"]["superseded_by"] == f"rw-cubespace-cubewheel-{size}"


def test_every_thruster_record_has_a_category_and_export_control_maps_are_whole(everything):
    """KB lint (K-10, K-11): required keys, and no export_control map split by a YAML comma."""
    known = {"eccn", "regime", "origin", "permit", "controlled", "note", "jurisdiction", "usml", "source",
             "basis", "status", "date", "notes", "origin_note"}
    for rid, r in everything.items():
        assert r.get("id") and r.get("name"), rid
        if rid.startswith("thr-"):
            assert r.get("category") == "thruster", rid
        ec = (r.get("performance") or {}).get("export_control") if isinstance(r.get("performance"), dict) else None
        if isinstance(ec, dict):
            assert all(v is not None for v in ec.values()), (rid, ec)
            assert set(ec) <= known, (rid, set(ec) - known)
    alv = everything["pl-av-alvium-1800c-1620m"]
    assert alv["performance"]["export_control"]["eccn"] == "not listed (silicon CMOS, verify with vendor)"
    assert len(alv["estimated"]) == 3


# --- export flags ----------------------------------------------------------------------------------

def test_export_flags_on_trackers_propulsion_and_gnss(everything):
    flagged = {rid: r["export"] for rid, r in everything.items() if r.get("export")}
    by_kind: dict[str, set[str]] = {}
    for rid, e in flagged.items():
        by_kind.setdefault(e["kind"], set()).add(rid)
    assert by_kind["star_tracker"] == {"st-hyperion-sagitta", "st-bct-nst", "st-terma-hest", "st-jena-astroaps",
                                       "st-sinclair-st16rt2", "st-arcsec-twinkle"}
    assert "st-cubespace-cubestar" not in flagged and "st-berlin-space-nst1" not in flagged   # 72 and 30 arcsec
    assert by_kind["propulsion"] == {rid for rid in everything if rid.startswith("thr-")} and len(by_kind["propulsion"]) == 17
    assert by_kind["gnss"] == {rid for rid in everything if rid.startswith("gps-")} and len(by_kind["gnss"]) == 6
    for e in flagged.values():
        assert e["status"] == "permit_check" and e["to_verify"] is True
        assert e["entry"] and e["source"] and set(e["basis"]) == {"en", "fr"}


def test_star_tracker_threshold_is_twenty_arcsec_or_better():
    mk = lambda acc: {"category": "star_tracker", "performance": {"accuracy_arcsec": acc}}   # noqa: E731
    assert status.export_flag(mk(20.0))["rule"] == "EC-STARTRACKER"
    assert status.export_flag(mk(2))["rule"] == "EC-STARTRACKER"
    assert status.export_flag(mk(20.1)) is None
    assert status.export_flag({"category": "star_tracker"}) is None          # no stated accuracy: no flag
    assert status.export_flag({"category": "thruster", "type": "cold_gas"})["rule"] == "EC-PROPULSION-EXPORT"
    own = status.export_flag({"category": "obc", "export": {"status": "none_known", "source": "vendor letter"}})
    assert own["status"] == "none_known" and own["derived"] == "record"


def _comp(cid, kb_id, name):
    return {"id": cid, "element_type": "component", "name": name, "kb_component_id": kb_id}


def test_bom_rule_and_notice():
    from spacecdf_server.services import bom_generator as bg
    rules = {r["id"]: r for r in bg.EXPORT_RULES}
    for rid in ("EC-STARTRACKER", "EC-PROPULSION-EXPORT", "EC-GNSS"):
        assert rules[rid]["label"] and rules[rid]["label_fr"] and rules[rid]["permit_fr"], rid
    assert "EC-STARTRACKER" in bg.export_control_of(_comp("s", "st-bct-nst", "Star tracker"))["rules"]
    assert "EC-STARTRACKER" not in bg.export_control_of(_comp("c", "st-cubespace-cubestar", "CubeStar"))["rules"]
    iod = bg.export_control_of(_comp("t", "thr-thrustme-npt30-1u", "Iodine thruster"))
    assert "EC-PROPULSION-EXPORT" in iod["rules"] and iod["permit_check"] and not iod["controlled"]
    assert "5504(a)(ii)" in iod["eccn"] and iod["permit"]
    # a part with no KB record: the rule reads the element
    own = bg.export_control_of({"id": "x", "element_type": "component", "name": "Own tracker",
                                "kb_spec": {"category": "star_tracker"}, "performance": {"accuracy_arcsec": 10}})
    assert "EC-STARTRACKER" in own["rules"]
    obc = bg.export_control_of(_comp("o", "obc-isis-iobc", "OBC"))
    assert not obc["permit_check"] and obc["rules"] == []

    els = [{"id": "sub", "element_type": "subsystem", "name": "AOCS", "subsystem_domain": "aocs"},
           {**_comp("s", "st-bct-nst", "Star tracker"), "parent_id": "sub", "mass_kg": 0.35},
           {**_comp("t", "thr-thrustme-npt30-1u", "Iodine thruster"), "parent_id": "sub", "mass_kg": 1.2}]
    flags = {f["flag"]: f for f in bg.export_assessment_flags(els)}
    assert flags["PART_STARTRACKER"]["permit_check"] and flags["PART_STARTRACKER"]["detail_fr"]
    assert flags["PART_PROPULSION_EXPORT"]["action_fr"]
    bom = bg.generate_bom_from_elements(els, "Test study", "3U")
    assert bom["legal_notice"]["en"] == LEGAL_NOTICE_EN and bom["legal_notice"]["fr"] == LEGAL_NOTICE_FR
    assert {x["name"] for x in bom["export_permit_check"]} == {"Star tracker", "Iodine thruster"}
    assert LEGAL_NOTICE_EN in bom["procurement_notes"]
    assert any(n.startswith("EXPORT PERMIT CHECK: Star tracker") for n in bom["procurement_notes"])


# --- the shared notice -----------------------------------------------------------------------------

def test_notice_is_held_once_between_its_markers():
    import spacecdf_common.legal_notice as mod
    src = open(mod.__file__, encoding="utf-8").read()
    assert src.count("# " + MARKER_OPEN) == 1 and src.count("# " + MARKER_CLOSE) == 1
    body = src[src.index("# " + MARKER_OPEN):src.index("# " + MARKER_CLOSE)]
    assert "LEGAL_NOTICE_EN" in body and "LEGAL_NOTICE_FR" in body
    assert LEGAL_NOTICE_EN.startswith("Notice. This material is provided for education.")
    assert LEGAL_NOTICE_EN.endswith("confirm with the authority concerned.")
    assert LEGAL_NOTICE_FR.startswith("Avis. Ce document est fourni à des fins de formation.")
    assert LEGAL_NOTICE_FR.endswith("vérifiez auprès de l'autorité compétente.")
    assert legal_notice("fr") == LEGAL_NOTICE_FR and legal_notice("fr-CA") == LEGAL_NOTICE_FR
    assert legal_notice("en") == legal_notice(None) == LEGAL_NOTICE_EN
    assert legal_notice_block("fr")["text"] == LEGAL_NOTICE_FR
    assert with_markers("en").splitlines()[0] == MARKER_OPEN and with_markers("en").splitlines()[-1] == MARKER_CLOSE


def test_no_second_copy_of_the_notice_text_in_the_packages():
    from pathlib import Path
    root = Path(__file__).resolve().parents[2] / "packages"
    hits = [p for p in root.rglob("*.py") if "/src/" in str(p)
            and "They are not legal advice, they are not guaranteed" in p.read_text(encoding="utf-8")]
    assert [p.name for p in hits] == ["legal_notice.py"]


class _SX:
    def __init__(self, lang):
        self.lang, self.study_id, self.study_name = lang, "s1", "Study"
        self.licensing, self.mission, self.rollup = {}, {}, {}


@pytest.mark.parametrize("lang, text", [("en", LEGAL_NOTICE_EN), ("fr", LEGAL_NOTICE_FR)])
def test_every_licensing_document_model_and_word_file_carries_the_notice(lang, text):
    from docx import Document
    from spacecdf_server.services import licensing_docs as ld
    from spacecdf_server.services.docx.regulatory import _generate_regulatory_docx, render_regulatory_docx
    for kind in ld.KINDS:
        model = ld._doc(kind, _SX(lang), [ld._sec("1", "Section", [ld._row("Item", "value")])])
        assert model["notice"] == text and model["legal_notice"]["en"] == LEGAL_NOTICE_EN, kind
        body = "\n".join(p.text for p in Document(io.BytesIO(render_regulatory_docx(model))).paragraphs)
        assert text in body, kind
        assert body.index(text) < body.index("Authority:"), kind          # on the first page, before the content
    legacy = "\n".join(p.text for p in Document(io.BytesIO(_generate_regulatory_docx("Study", {}))).paragraphs)
    assert LEGAL_NOTICE_EN in legacy


def test_every_regulatory_generator_carries_the_notice():
    import inspect
    from spacecdf_server.services import regulatory as reg
    for name in ("generate_rsssa_template", "generate_itu_api_filing", "generate_copuos_registration",
                 "generate_eol_report", "generate_export_assessment"):
        fn = getattr(reg, name)
        src = inspect.getsource(fn)
        assert '"legal_notice": legal_notice_block()' in src and "LEGAL_NOTICE_EN," in src, name
    out = reg.generate_eol_report(study_name="Study", orbit_altitude_km=520.0)
    assert out["legal_notice"]["fr"] == LEGAL_NOTICE_FR and out["notes"][0] == LEGAL_NOTICE_EN
