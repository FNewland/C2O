"""Open-loop frequency response in the control result (additive, for Bode plots)."""
import math
from pathlib import Path

import numpy as np
import pytest

from c2o_gnc_lab import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_bode_data_crosses_0_db_at_the_crossover_with_the_reported_phase_margin():
    r = cases.run_case(str(EX / "eosat1_control.yaml"))
    for mode, lp in r.data["loops"].items():
        for ax in lp["axes"]:
            b = lp["bode"][ax["axis"]]
            w, g, ph = map(np.asarray, (b["w_rad_s"], b["gain_db"], b["phase_deg"]))
            wc = float(np.exp(np.interp(0.0, -g, np.log(w))))          # gain falls with frequency
            assert wc == pytest.approx(ax["crossover_rad_s"], rel=1e-3)
            pm = 180.0 + float(np.interp(math.log(wc), np.log(w), ph))
            assert pm == pytest.approx(ax["phase_margin_delay_deg"], abs=0.05)
