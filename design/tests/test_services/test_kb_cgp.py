"""Controlled Goods Program screening (2026-12-04, docs/compliance/CGP_EXPORT_REVIEW.md §4.3, E4, E5).

* every KB component carries a ``cgp`` field: ``not_listed``, ``controlled_good`` (with schedule
  section and ECL item) or ``to_verify``;
* liquid chemical propulsion with a Group 6 propellant is a controlled good; gas- and
  solid-stored propellants (xenon, indium, iodine) are not listed; the HPGP-01 entry is ADN;
* ``services/cgp.py`` classifies propellants and applies USML XV(e)(11)(iv) to US-origin electric
  propulsion;
* the BOM rules EC-CGP-PROP / EC-CGP-PROPELLANT / EC-CGP-5504G / EC-CGP-ITAR read the field;
* the export assessment uses aperture thresholds, the ECL Group 1 Category 5 Part 2 reading with
  the authentication exclusion, and the CGP propulsion check in place of "Isp > 250 s".
"""
from __future__ import annotations

import pytest

from spacecdf_server.services import cgp


@pytest.fixture(scope="module")
def kb():
    from spacecdf_kb.loader import KnowledgeBase
    k = KnowledgeBase()
    k.load()
    return k


def _all(kb):
    return [c for stem in kb.categories for c in kb.search_components(category=stem)]


def test_every_component_has_a_valid_cgp_field(kb):
    comps = _all(kb)
    assert len(comps) > 200
    for c in comps:
        n = cgp.normalise(c.get("cgp"))
        assert n is not None, c["id"]
        if n["status"] == "controlled_good":
            assert n["schedule"] and n["ecl"], c["id"]


def test_thruster_classes(kb):
    thr = {c["id"]: c for c in kb.search_components(category="thrusters")}
    status = {k: c["cgp"]["status"] for k, c in thr.items()}
    for k in ("thr-aerojet-mr103", "thr-aerojet-mr111", "thr-moog-monarc-22"):
        assert status[k] == "controlled_good" and "6-4.C.2.a" in thr[k]["cgp"]["ecl"]
    for k in ("thr-nammo-lmp103s-1n", "thr-nanoavionics-epss", "thr-bradford-hpgp01"):
        assert status[k] == "controlled_good" and "6-4.C.4.b.2" in thr[k]["cgp"]["ecl"]
    for k in ("thr-thrustme-npt30-1u", "thr-thrustme-npt30-1-5u", "thr-enpulsion-nano-r3", "thr-busek-bht200"):
        assert status[k] == "not_listed"
    assert status["thr-gom-nanoprop3u"] == "to_verify"       # butane stored as a liquid (question C2)


def test_hpgp01_is_adn_not_nitrogen(kb):
    h = next(c for c in kb.search_components(category="thrusters") if c["id"] == "thr-bradford-hpgp01")
    assert "LMP-103S" in h["performance"]["propellant"] and h["type"] == "monopropellant"
    assert cgp.classify_propellant(h["performance"]["propellant"])["class"] == "group6"


@pytest.mark.parametrize("name, cls, ecl", [
    ("hydrazine", "group6", "6-4.C.2.a"), ("MMH", "group6", "6-4.C.2.b"), ("MON-3", "group6", "6-4.C.4.a.4"),
    ("LMP-103S (ADN-based)", "group6", "6-4.C.4.b.2"), ("adn_green", "group6", "6-4.C.4.b.2"),
    ("AF-M315E", "excluded_liquid", "6-4.C.3"), ("butane", "liquefied_gas", ""), ("R-236fa", "liquefied_gas", ""),
    ("iodine_solid", "solid", ""), ("indium (FEEP)", "solid", ""), ("xenon", "gas", ""), ("nitrogen", "gas", ""),
    ("ammonia", "liquefied_gas", ""), ("", "unknown", ""),
])
def test_classify_propellant(name, cls, ecl):
    r = cgp.classify_propellant(name)
    assert r["class"] == cls and r["ecl"] == ecl


def test_propulsion_rules():
    mono = cgp.propulsion(propellant="LMP-103S")
    assert mono["status"] == "controlled_good"
    assert set(mono["rules"]) == {"EC-CGP-PROP", "EC-CGP-PROPELLANT"} and "1-9.A.6.f" in mono["ecl"]
    han = cgp.propulsion(propellant="AF-M315E")
    assert han["status"] == "controlled_good" and han["rules"] == ["EC-CGP-PROP"]
    iodine = cgp.propulsion(propellant="iodine", kind="gridded_ion", thrust_n=0.0011, isp_s=2450, power_w=65)
    assert iodine["status"] == "not_listed" and not iodine["rules"]
    # Isp above 1 500 s alone does not meet XV(e)(11)(iv); thrust above 300 mN with it does (US origin)
    assert cgp.propulsion(propellant="xenon", kind="electric_hall", us_origin=True,
                          thrust_n=0.29, isp_s=3000, power_w=5000)["status"] == "not_listed"
    big = cgp.propulsion(propellant="xenon", kind="electric_hall", us_origin=True, thrust_n=0.35, isp_s=1600)
    assert big["status"] == "controlled_good" and "EC-CGP-ITAR" in big["rules"]
    assert cgp.propulsion(propellant="xenon", us_origin=True, power_w=20_000, isp_s=1800)["status"] == "controlled_good"
    assert cgp.propulsion(propellant="butane")["status"] == "to_verify"


def test_bom_rules_read_the_cgp_field():
    from spacecdf_server.services.bom_generator import export_assessment_flags, export_control_of
    mono = {"id": "t", "element_type": "component", "name": "Green monoprop", "kb_component_id": "thr-nammo-lmp103s-1n"}
    ec = export_control_of(mono)
    assert ec["cgp"]["status"] == "controlled_good" and ec["cgp_controlled"] and ec["controlled"]
    assert {"EC-CGP-PROP", "EC-CGP-PROPELLANT"} <= set(ec["rules"])
    iod = export_control_of({"id": "i", "element_type": "component", "name": "Iodine thruster",
                             "kb_component_id": "thr-thrustme-npt30-1u"})
    assert iod["cgp"]["status"] == "not_listed" and not iod["cgp_controlled"]
    assert not [r for r in iod["rules"] if r.startswith("EC-CGP")]
    # the team's own entry wins over the KB
    own = export_control_of({"id": "x", "element_type": "component", "name": "Custom OBC",
                             "performance": {"cgp": {"status": "controlled_good", "schedule": "s. 2", "ecl": "USML XV(e)"}}})
    assert "EC-CGP-ITAR" in own["rules"]
    # a part with no cgp data: the total-dose rule (5504.2.g candidate, to verify)
    rad = export_control_of({"id": "r", "element_type": "component", "name": "Rad-hard FPGA",
                             "performance": {"tid_krad": 1000}})
    assert rad["cgp"]["status"] == "to_verify" and "EC-CGP-5504G" in rad["rules"] and not rad["controlled"]
    flags = {f["flag"]: f for f in export_assessment_flags([mono])}
    assert {"PART_CGP_PROP", "PART_CGP_PROPELLANT"} <= set(flags)
    assert flags["PART_CGP_PROP"]["severity"] == "HIGH"
    assert "Defence Production Act" in flags["PART_CGP_PROP"]["canadian_regime"]


def test_novatel_is_not_us():
    from spacecdf_server.services.bom_generator import _assess_export
    assert _assess_export({"manufacturer": "NovAtel"}) == "none"
    assert _assess_export({"manufacturer": "Busek"}) == "EAR"


def test_export_assessment_imaging_thresholds():
    from spacecdf_server.services.regulatory import generate_export_assessment

    def fl(**kw):
        out = generate_export_assessment(study_name="x", **kw)
        return {f["flag"] for f in out["sections"]["automated_flags"]["flags"]}, out
    assert not fl(gsd_m=1.5, aperture_m=0.03)[0] & {"IMAGER_APERTURE_USML", "IMAGER_APERTURE_9A515"}
    assert "IMAGER_APERTURE_9A515" in fl(aperture_m=0.40)[0]
    assert "IMAGER_APERTURE_USML" in fl(aperture_m=0.60)[0]
    assert "IMAGER_BEYOND_NIR" in fl(spectral_max_nm=1700)[0]
    f, out = fl(gsd_m=1.5)
    assert "Group 6" not in str(out["sections"]["imaging_assessment"])


def test_export_assessment_encryption():
    from spacecdf_server.services.regulatory import generate_export_assessment
    a = generate_export_assessment(has_encryption=True, encryption_bits=256, encryption_mode="authentication")
    flags = {f["flag"]: f for f in a["sections"]["automated_flags"]["flags"]}
    assert "AUTHENTICATION_ONLY" in flags and "ENCRYPTION_CONTROLLED" not in flags
    assert a["sections"]["encryption_assessment"]["wassenaar_cat5"]["value"] is False
    c = generate_export_assessment(has_encryption=True, encryption_bits=256, encryption_mode="confidentiality")
    cf = {f["flag"]: f for f in c["sections"]["automated_flags"]["flags"]}
    assert "1-5.A.2" in cf["ENCRYPTION_CONTROLLED"]["canadian_regime"]
    assert "Group 5" not in cf["ENCRYPTION_CONTROLLED"]["canadian_regime"]


def test_export_assessment_cgp_propulsion_and_wording():
    from spacecdf_server.services.regulatory import generate_export_assessment
    mono = generate_export_assessment(has_propulsion=True, propellant="LMP-103S", isp_s=220)
    flags = {f["flag"] for f in mono["sections"]["automated_flags"]["flags"]}
    assert {"CGP_PROPULSION_MODULE", "CGP_PROPELLANT"} <= flags and "HIGH_ISP_PROPULSION" not in flags
    cg = next(c for c in mono["sections"]["classifications"] if c["regime"] == "Controlled Goods Program (PSPC)")
    assert cg["controlled_goods"] is True
    assert mono["sections"]["cgp_assessment"]["controlled_goods"]["value"] is True

    iod = generate_export_assessment(has_propulsion=True, propellant="iodine", propulsion_type="gridded_ion",
                                     isp_s=2450, thrust_n=0.0011, propulsion_power_w=65)
    iflags = {f["flag"] for f in iod["sections"]["automated_flags"]["flags"]}
    assert not [f for f in iflags if f.startswith("CGP_")]
    cg = next(c for c in iod["sections"]["classifications"] if c["regime"] == "Controlled Goods Program (PSPC)")
    assert cg["controlled_goods"] is False and "non-registration" in cg["action"]
    text = str(iod)
    assert "Controlled Goods Directorate" not in text
    assert "Satellite systems are controlled goods" not in text
    assert "regardless of nationality" not in text


def test_export_assessment_parts_5504g_and_itar():
    from spacecdf_server.services.regulatory import generate_export_assessment
    out = generate_export_assessment(kb_components=[
        {"name": "GR712RC", "manufacturer": "Frontgrade Gaisler", "performance": {"tid_krad": 300}},
        {"name": "Hardened ASIC", "manufacturer": "X", "performance": {"tid_krad": 1000}},
        {"name": "US tracker", "manufacturer": "Y", "export_control": {"eccn": "USML XV(e)(16)"}},
    ])
    flags = {f["flag"]: f for f in out["sections"]["automated_flags"]["flags"]}
    assert [c["component"] for c in flags["CGP_5504G_CANDIDATE"]["components"]] == ["Hardened ASIC"]
    assert [c["component"] for c in flags["CGP_ITAR_PARTS"]["components"]] == ["US tracker"]
    assert "s. 2" in flags["CGP_ITAR_PARTS"]["canadian_regime"]
