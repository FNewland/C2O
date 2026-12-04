"""Thin adapters with keyword SI inputs, called by the benchmark files in ``benchmarks/``
(``method: c2o_optpay.benchfns:<name>``). Each returns one float."""
from __future__ import annotations

import math

from . import datavol as dv
from . import geometry as geo
from . import mtf as m
from . import radiometry as rad


# geometry ---------------------------------------------------------------------------
def gsd_m(alt_m, pitch_m, focal_m):
    return geo.gsd_nadir(alt_m, pitch_m, focal_m)


def fov_rad(n_px, pitch_m, focal_m):
    return geo.fov_full(n_px, pitch_m, focal_m)


def swath_flat_m(alt_m, n_px, pitch_m, focal_m):
    return geo.swath_flat(alt_m, geo.fov_full(n_px, pitch_m, focal_m))


def swath_spherical_scan_m(alt_m, half_scan_rad, r_earth_m):
    return geo.swath_spherical(alt_m, 2.0 * half_scan_rad, r_earth_m)


def edge_view_zenith_rad(alt_m, half_scan_rad, r_earth_m):
    return geo.view(alt_m, half_scan_rad, r_earth_m).view_zenith_rad


def swath_spherical_m(alt_m, n_px, pitch_m, focal_m, r_earth_m):
    return geo.swath_spherical(alt_m, geo.fov_full(n_px, pitch_m, focal_m), r_earth_m)


def edge_cross_m(alt_m, n_px, pitch_m, focal_m, r_earth_m):
    fov = geo.fov_full(n_px, pitch_m, focal_m)
    return geo.footprint(alt_m, geo.ifov(pitch_m, focal_m), fov / 2.0, r_earth_m)[0]


def ground_speed_m_s(alt_m, r_earth_m):
    return geo.ground_speed(alt_m, r_earth_m)


def ground_track_period_s(alt_m, r_earth_m):
    """2 pi R / v_g: the time the sub-satellite point needs to go once round the Earth."""
    return 2.0 * math.pi * r_earth_m / geo.ground_speed(alt_m, r_earth_m)


def matched_line_rate_hz(alt_m, pitch_m, focal_m, r_earth_m):
    return geo.matched_line_rate(geo.ground_speed(alt_m, r_earth_m), geo.gsd_nadir(alt_m, pitch_m, focal_m))


def geolocation_m(alt_m, angle_rad):
    return geo.geolocation_error(alt_m, angle_rad)


# radiometry -------------------------------------------------------------------------
def photons_emva(e_w_m2, area_m2, t_s, wl_m):
    return rad.photons_from_irradiance(e_w_m2, area_m2, t_s, wl_m)


def cone_ratio(f_number):
    return rad.image_irradiance(1.0, 1.0, f_number, exact=True) / rad.image_irradiance(1.0, 1.0, f_number)


def _det(pitch_m=5.5e-6, n_px=1, bits=12, read_noise_e=0.0, full_well_e=math.inf, dark_e_per_s=0.0,
         gain_e_per_dn=None):
    return rad.Detector(pitch_m=pitch_m, n_px=n_px, bits=bits, read_noise_e=read_noise_e,
                        full_well_e=full_well_e, dark_e_per_s=dark_e_per_s, gain_e_per_dn=gain_e_per_dn)


def signal_e(l_w_m2_um_sr, centre_m, width_m, transmittance, qe, f_number, focal_m, pitch_m, t_s):
    band = rad.Band("b", centre_m, width_m, transmittance, qe)
    return rad.signal_electrons(l_w_m2_um_sr * 1e6, band, f_number, _det(pitch_m), t_s,
                                route="etendue", focal_m=focal_m)


def snr_max_db(full_well_e, read_noise_e):
    return rad.to_db20(rad.snr_max(_det(read_noise_e=read_noise_e, full_well_e=full_well_e, gain_e_per_dn=0.0)))


def threshold_e(read_noise_e):
    return rad.threshold_electrons(_det(read_noise_e=read_noise_e, gain_e_per_dn=0.0))


def snr_px(l_w_m2_um_sr, centre_m, width_m, transmittance, qe, f_number, focal_m, pitch_m, t_s,
           read_noise_e, full_well_e, dark_e_per_s, bits):
    det = _det(pitch_m, 1, int(bits), read_noise_e, full_well_e, dark_e_per_s)
    band = rad.Band("b", centre_m, width_m, transmittance, qe)
    s = rad.signal_electrons(l_w_m2_um_sr * 1e6, band, f_number, det, t_s, route="etendue", focal_m=focal_m)
    return rad.snr(s, det, t_s)


# MTF --------------------------------------------------------------------------------
def mtf_diffraction_s(s):
    return m.diffraction_s(s)


def mtf_diffraction_nyquist(wl_m, f_number, pitch_m):
    return m.diffraction(m.nyquist(pitch_m), wl_m, f_number)


def mtf_detector(nu_px):
    return m.detector(nu_px)


def mtf_smear(nu_px, smear_px):
    return m.smear(nu_px, smear_px)


def mtf_jitter(nu_px, sigma_px):
    return m.jitter(nu_px, sigma_px)


def mtf_jitter_sine(nu_px, amplitude_px):
    return m.jitter_sine(nu_px, amplitude_px)


def smear_px_matched(alt_m, pitch_m, focal_m, r_earth_m, t_s):
    return geo.smear_pixels(t_s, geo.ground_speed(alt_m, r_earth_m), geo.gsd_nadir(alt_m, pitch_m, focal_m))


def mtf_system(wl_m, f_number, pitch_m, focal_m, alt_m, r_earth_m, t_s, jitter_px, aberration_nyq, along):
    sm = smear_px_matched(alt_m, pitch_m, focal_m, r_earth_m, t_s)
    out = m.system(0.5, wl_m, f_number, pitch_m, smear_px=sm, jitter_px=jitter_px, aberration_nyq=aberration_nyq)
    return out["along" if along else "across"]


# data -------------------------------------------------------------------------------
def raw_rate_bps(n_px, n_bands, bits, line_rate_hz):
    return dv.raw_rate(int(n_px), int(n_bands), int(bits), line_rate_hz)


def frame_bits(n_px, n_bands, bits, lines):
    return dv.frame_bits(int(n_px), int(n_bands), int(bits), lines)


def downlink_s(volume_bits, rate_bps, efficiency):
    return dv.downlink_time(volume_bits, rate_bps, efficiency)
