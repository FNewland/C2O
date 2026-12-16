"""EOSAT-1: the tool reproduces the numbers of volume P1's analysis scripts through its own
case files and API (the scripts' JSON outputs are read as data; the scripts are not run).

Tolerances: the tool and the book scripts use the same closed forms, GM and Earth radius, so
most agreements are to 1e-9 relative. Earth rotation uses c2o_core's OMEGA_EARTH (WGS-84
7.292115e-5 rad/s) where the book uses 2 pi / 86164.0905 s: 1e-6 relative.
"""
import math
import re

import pytest

from optpay_testutil import EXAMPLES, book_json
from c2o_optpay.cases import run_case

TIGHT = 1e-9


@pytest.fixture(scope="module")
def runs(repo):
    root = repo / "sim" / "configs" / "eosat1"
    return {k: run_case(EXAMPLES / f"eosat1_{k}.yaml", root) for k in ("geometry", "radiometry", "mtf", "datavol")}


@pytest.fixture(scope="module")
def base(repo):
    return book_json(repo, "00_baseline_check.json")


def test_h1_geometry(runs, base):
    n, h1 = runs["geometry"].data["nadir"], base["H1"]
    for ours, theirs in (("gsd_m", "gsd_m"), ("ifov_urad", "ifov_urad"), ("fov_deg", "full_fov_deg"),
                         ("swath_flat_km", "swath_flat_km"), ("swath_spherical_km", "swath_spherical_km"),
                         ("edge_slant_range_km", "edge_slant_range_km"), ("edge_cross_m", "gsd_edge_cross_m")):
        assert n[ours] == pytest.approx(h1[theirs], rel=TIGHT), ours


def test_h2_sampling_and_data(runs, base):
    at, dv, h2 = runs["geometry"].data["along_track"], runs["datavol"].data, base["H2"]
    assert at["v_ground_km_s"] == pytest.approx(h2["v_ground_km_s"], rel=TIGHT)
    assert at["line_rate_matched_hz"] == pytest.approx(h2["line_rate_matched_hz"], rel=TIGHT)
    assert at["dwell_matched_ms"] == pytest.approx(h2["dwell_ms"], rel=TIGHT)
    assert at["oversampling"] == pytest.approx(h2["along_track_oversampling"], rel=TIGHT)
    assert at["along_spacing_m"] == pytest.approx(h2["along_sample_cfg_m"], rel=TIGHT)
    assert at["strip_km"] == pytest.approx(h2["strip_km_at_cfg_rate"], rel=TIGHT)
    assert dv["raw_rate_mbps"] == pytest.approx(h2["data_rate_at_cfg_line_rate_mbps"], rel=TIGHT)
    assert dv["raw_rate_matched_mbps"] == pytest.approx(h2["data_rate_matched_mbps"], rel=TIGHT)
    assert dv["frame_MB"] == pytest.approx(h2["frame_MB"], rel=TIGHT)
    assert dv["frame_to_image"] == pytest.approx(h2["frame_to_cfg_ratio"], rel=TIGHT)
    assert dv["frame_downlink_s"] == pytest.approx(h2["t_dump_raw_frame_s"], rel=TIGHT)
    assert dv["image_downlink_s"] == pytest.approx(h2["t_dump_cfg_image_s"], rel=TIGHT)
    eq = runs["geometry"].data["ground_speed_rotating"][0]
    assert eq["lat_deg"] == 0.0
    assert eq["v_ground_km_s"] == pytest.approx(h2["v_ground_with_rotation_equator_km_s"], rel=1e-6)


def test_h3_radiometry(runs, base):
    bands = runs["radiometry"].data["bands"]
    for b, ref in base["H3"]["bands"].items():
        typ, mx = bands[b]["levels"]["typ"], bands[b]["levels"]["max"]
        assert typ["signal_e"] == pytest.approx(ref["signal_e"], rel=TIGHT)
        assert typ["signal_cone_e"] == pytest.approx(ref["signal_e_exact_cone"], rel=TIGHT)
        assert typ["snr_full"] == pytest.approx(ref["snr_full"], rel=TIGHT)
        assert typ["shot_limit"] == pytest.approx(ref["shot_limit_snr"], rel=TIGHT)
        assert typ["other_times"]["2 ms"]["snr_full"] == pytest.approx(ref["snr_full_default_2ms"], rel=TIGHT)
        assert typ["snr_aggregate"]["300"] == pytest.approx(ref["snr_300m"], rel=TIGHT)
        assert typ["snr_aggregate"]["1000"] == pytest.approx(ref["snr_1km"], rel=TIGHT)
        assert typ["nedl"] == pytest.approx(ref["nedl_full"], rel=TIGHT)
        assert mx["well_fill"] == pytest.approx(ref["lmax_fill"], rel=TIGHT)
    d = runs["radiometry"].data["detector"]
    assert d["aperture_mm"] == pytest.approx(base["H3"]["aperture_mm"], rel=TIGHT)
    assert d["n_aggregate"]["300"] == pytest.approx(base["H3"]["n_px_300m"], rel=TIGHT)
    # the example exits 1 on purpose: every band saturates at Lmax (P1 H3 finding, Q3)
    sat = [c for c in runs["radiometry"].checks if c.key == "optpay.check.no_saturation"]
    assert len(sat) == 4 and not any(c.passed for c in sat)
    assert all(c.passed for c in runs["radiometry"].checks if c.key == "optpay.check.snr_spec")


def test_h4_mtf(runs, base):
    common, bands = runs["mtf"].data["common"], runs["mtf"].data["bands"]
    h4 = base["H4"]
    assert common["detector_nyquist"] == pytest.approx(h4["mtf_detector"], rel=TIGHT)
    assert common["smear_px"] == pytest.approx(h4["smear_px"], rel=TIGHT)
    assert common["smear_nyquist"] == pytest.approx(h4["mtf_smear"], rel=TIGHT)
    assert common["jitter_nyquist"] == pytest.approx(h4["mtf_jitter"], rel=TIGHT)
    for b, ref in h4["bands"].items():
        nyq = bands[b]["at"]["0.5"]
        assert nyq["diffraction"] == pytest.approx(ref["mtf_diffraction"], rel=TIGHT)
        assert nyq["diffraction_numeric"] == pytest.approx(ref["mtf_diffraction_numeric"], abs=1e-12)
        assert nyq["across"] == pytest.approx(ref["mtf_system_across"], rel=TIGHT)
        assert nyq["along"] == pytest.approx(ref["mtf_system_along"], rel=TIGHT)
        assert bands[b]["Q"] == pytest.approx(ref["Q"], rel=TIGHT)
        assert bands[b]["depth_of_focus_pm_um"] == pytest.approx(ref["depth_of_focus_pm_um"], rel=TIGHT)
        assert bands[b]["airy_diameter_um"] == pytest.approx(ref["airy_diam_um"], rel=2e-3)   # book 2.44, tool 2.4393


def test_h6_geolocation(runs, base):
    g = runs["geometry"].data["geolocation"]
    assert g[0]["ground_m"] == pytest.approx(base["H6"]["geoloc_1sigma_m"], rel=TIGHT)
    assert g[0]["in_gsd"] == pytest.approx(base["H6"]["geoloc_in_gsd"], rel=1e-8)
    assert g[2]["ground_m"] == pytest.approx(base["H6"]["manual_full_quality_0p1deg_m"], rel=TIGHT)


def test_ch02_altitude_sweep_and_rotation(runs, repo):
    ch02 = book_json(repo, "ch02_geometry.json")
    for row in runs["geometry"].data["vs_altitude"]:
        ref = ch02["WE2_1"][f"{row['altitude_km']:.0f}"]
        assert row["gsd_m"] == pytest.approx(ref["gsd"], rel=TIGHT)
        assert row["swath_flat_km"] == pytest.approx(ref["swath_flat"], rel=TIGHT)
        assert row["swath_spherical_km"] == pytest.approx(ref["swath_sph"], rel=TIGHT)
        assert row["edge_cross_m"] == pytest.approx(ref["edge_gsd_cross"], rel=TIGHT)
        assert row["edge_along_m"] == pytest.approx(ref["edge_gsd_along"], rel=TIGHT)
        assert row["edge_cross_flat_m"] == pytest.approx(ref["edge_gsd_cross_flat"], rel=TIGHT)
        assert row["edge_along_flat_m"] == pytest.approx(ref["edge_gsd_along_flat"], rel=TIGHT)
        assert row["edge_slant_range_km"] == pytest.approx(ref["edge_range"], rel=TIGHT)
        assert row["edge_view_zenith_deg"] == pytest.approx(ref["edge_view_zenith_deg"], rel=TIGHT)
    rot = {r["lat_deg"]: r["v_ground_km_s"] for r in runs["geometry"].data["ground_speed_rotating"]}
    for ref in ch02["rotation_table"]:
        if float(ref["lat"]) in rot:
            assert rot[float(ref["lat"])] == pytest.approx(ref["v_rel"], rel=1e-6)


def test_ch02_p1_40deg_fov(repo):
    """P1 problem 2.1: a 40 deg FOV at 513 km (spherical edge sample and swath)."""
    from c2o_optpay import geometry as geo
    ref = book_json(repo, "ch02_geometry.json")["P1_40deg"]
    ifov = 5.5e-6 / 84.5e-3
    cross, along = geo.footprint(513e3, ifov, math.radians(20.0), 6371e3)
    assert cross == pytest.approx(ref["edge_gsd_cross"], rel=TIGHT)
    assert along == pytest.approx(ref["edge_gsd_along"], rel=TIGHT)
    assert geo.footprint(513e3, ifov, math.radians(20.0), None)[0] == pytest.approx(ref["flat_cross"], rel=TIGHT)
    assert geo.swath_spherical(513e3, math.radians(40.0), 6371e3) / 1e3 == pytest.approx(ref["swath"], rel=TIGHT)


def test_ch06_saturation_and_nedl(runs, repo):
    ch06 = book_json(repo, "ch06_radiometry.json")
    bands = runs["radiometry"].data["bands"]
    for b in ("443", "560", "665", "865"):
        r3, r4 = ch06["R3"]["bands"][b], ch06["R4"][b]
        typ = bands[b]["levels"]["typ"]
        assert typ["nedl_aggregate"]["1000"] == pytest.approx(r3["nedl_1km"], rel=TIGHT)
        assert typ["other_times"]["2 ms"]["snr_aggregate"]["1000"] == pytest.approx(r3["snr_1km_2ms"], rel=TIGHT)
        assert bands[b]["saturation_radiance"] == pytest.approx(r4["L_sat"], rel=TIGHT)
        assert bands[b]["saturation"]["max"]["t_for_90pct_ms"] == pytest.approx(r4["t_for_Lmax_90pct_ms"], rel=TIGHT)
        assert bands[b]["snr_spec"]["side_for_spec_m"] == pytest.approx(r3["side_for_spec_m"], rel=TIGHT)
        assert bands[b]["snr_spec"]["margin"] == pytest.approx(r3["margin_1km"], rel=TIGHT)


def test_ch07_mtf_extra_frequencies(runs, repo):
    ch07 = book_json(repo, "ch07_mtf_budget.json")
    bands = runs["mtf"].data["bands"]
    for b, ref in ch07["M10"].items():
        assert bands[b]["at"]["0.25"]["across"] == pytest.approx(ref["at_0p25"], rel=1e-9)
        assert bands[b]["at"]["0.75"]["across"] == pytest.approx(ref["at_0p75"], rel=1e-9)
    from c2o_optpay import mtf as m
    assert m.jitter_sine(0.5, 0.2) == pytest.approx(ch07["M4"]["J0_limit"], abs=1e-9)   # book: J0 by quadrature
    for d, ref in ch07["M9"].items():
        assert m.smear(0.5, float(d)) == pytest.approx(ref, abs=1e-12)


def test_ch11_data_chain(runs, repo):
    ch11 = book_json(repo, "ch11_data_chain.json")
    dv = runs["datavol"].data
    a, b, e = ch11["A"], ch11["B"], ch11["E"]
    assert dv["bytes_per_line"] == pytest.approx(a["bytes_per_line"])
    assert dv["image_readout_s"] == pytest.approx(a["readout_time_4MiB_s"], rel=TIGHT)
    assert dv["raw_frames_in_store"] == pytest.approx(b["raw_frames_in_store"], rel=TIGHT)
    assert dv["capacity_MB_per_day"] * 1e6 == pytest.approx(e["capacity_bytes"]["all_contact_at_HIGH"], rel=TIGHT)
    assert dv["frame_downlink_s"] / 3600 == pytest.approx(e["t_dump_raw_frame_h"], rel=TIGHT)
    # Disagreement recorded, not hidden: ch11 divides the 20 000 MB store by "4.0" and prints
    # 5000 courseware images, but the same volume (H2, O1) treats the image as 4 MiB.
    assert b["courseware_images_in_store"] == 5000.0
    assert dv["images_in_store"] == pytest.approx(20000e6 / (4 * 2 ** 20), rel=TIGHT)   # 4768.4


def test_ch11_one_frame_per_orbit(repo, tmp_path):
    """15.24 frames a day (one per orbit) generates 1534 MB/day and fills the store in 13.0 days."""
    ch11 = book_json(repo, "ch11_data_chain.json")
    case = tmp_path / "orbit.yaml"
    case.write_text(f"schema: c2o.optpay.datavol/1\ninstrument: {EXAMPLES / 'eosat1_instrument.yaml'}\n"
                    "frames_per_day: 15.24\ncheck_note: x\n", encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(case, repo / "sim" / "configs" / "eosat1")
    case.write_text(f"schema: c2o.optpay.datavol/1\ninstrument: {EXAMPLES / 'eosat1_instrument.yaml'}\n"
                    "frames_per_day: 15.24\nchecks: {downlink_closes: true}\n", encoding="utf-8")
    r = run_case(case, repo / "sim" / "configs" / "eosat1")
    assert r.data["generated_raw_MB_per_day"] * 1e6 == pytest.approx(
        ch11["E"]["generated_per_day_one_frame_per_orbit_bytes"], rel=TIGHT)
    assert not r.passed          # 713 MB/day compressed against 258 MB/day of downlink


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF Phase A sizing (MIT) and the tool agree at EOSAT-1's point."""
    import sys
    sys.path.insert(0, str(repo / "design" / "packages" / "spacecdf-common" / "src"))
    from spacecdf_common.physics import payload_sizing as ps
    from c2o_optpay import geometry as geo
    assert ps.native_gsd_m(513.0, 5.5, 84.5) == pytest.approx(geo.gsd_nadir(513e3, 5.5e-6, 84.5e-3), rel=1e-12)
    cam = ps.camera_geometry(altitude_km=513.0, pixel_pitch_um=5.5, resolution_px=(8192, 2048), focal_length_mm=84.5)
    fov = geo.fov_full(8192, 5.5e-6, 84.5e-3)
    assert cam["swath_km"] == round(geo.swath_flat(513e3, fov) / 1e3, 1)
    assert cam["fov_deg"] == round(math.degrees(fov), 2)
    assert ps.ground_speed_km_s(513.0) * 1e3 == pytest.approx(geo.ground_speed(513e3, 6378.137e3), rel=1e-12)   # SpaceCDF radius since December 2026
    # P1-DR-01: size_optical_imager puts the full angle Np/f inside tan(./2), 2.4 % above the swath
    s = ps.size_optical_imager(gsd_m=33.39, altitude_km=513, pixel_size_um=5.5, swath_pixels=8192, f_number=8)
    assert s.swath_km / (geo.swath_flat(513e3, fov) / 1e3) == pytest.approx(1.024, abs=0.001)


def test_eosat1_loader_finding_and_bands(repo, eosat1_inst):
    from c2o_core import eosat1
    cfg = eosat1.load(repo / "sim" / "configs" / "eosat1")
    f = [x for x in cfg.check_consistency() if x.code == "payload-swath"][0]
    sw, gsd = (float(x) for x in re.search(r"swath ([\d.]+) km and GSD ([\d.]+) m", f.message).groups())
    assert sw == round(eosat1_inst.alt_m * math.tan(eosat1_inst.fov_rad / 2) * 2 / 1e3, 1)
    assert gsd == round(eosat1_inst.gsd_m, 1)
    bands = cfg.raw("mission.yaml:payload.bands")
    assert [round(b.centre_m * 1e9) for b in eosat1_inst.bands] == list(bands)
    assert "optics.f_number" in eosat1_inst.extension_keys      # X-02 is labelled [EXTENSION]
    assert "[EXTENSION]" in eosat1_inst.provenance["optics.f_number"]
    assert "payload.yaml" in eosat1_inst.provenance["optics.focal_length"]
