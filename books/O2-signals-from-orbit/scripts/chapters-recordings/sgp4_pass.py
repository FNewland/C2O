"""SGP4 (Skyfield) Doppler of the 4 Aug 2026 T-MicroSat-2 pass over Cambridge, Ontario."""
import numpy as np
from skyfield.api import EarthSatellite, load, wgs84
TLE_FRESH = ("1 68433U 26067T   26215.86354985  .00004214  00000-0  21159-3 0  9991",
             "2 68433  97.4598 173.5270 0003654 249.6347 110.4494 15.17825338 19169")
TLE_STALE = ("1 68433U 26067T   26277.89093162  .00003925  00000+0  19483-3 0  9993",
             "2 68433  97.4700 234.7214 0007083  51.4103 308.7765 15.18257310 28579")
ts = load.timescale()
station = wgs84.latlon(43.3601, -80.3127, elevation_m=265)


def doppler(tle, tq, f=401.025e6):
    sat = EarthSatellite(tle[0], tle[1], "TMS", ts)
    topo = (sat - station).at(ts.utc(2026, 8, 4, 8, 15, tq))
    dop = -f * topo.frame_latlon_and_rates(station)[5].km_per_s / 299792.458
    el, _, dist = topo.altaz()
    return dop, el.degrees, dist.km
