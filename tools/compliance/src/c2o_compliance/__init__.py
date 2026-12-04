"""c2o_compliance: debris-mitigation compliance evidence (tool T20, owner volume L2, MIT).

Modules
  atmosphere  density models: CIRA-72 exponential (the configuration's method), its
              F10.7 scaling, SpaceCDF's NRLMSIS 2.1 global-mean table
  lifetime    circular and eccentric drag decay, closed form, probabilistic lifetime over a
              solar cycle (ESSB-ST-U-007 6.2), SpaceCDF's dated decay
  disposal    perigee-lowering delta-v
  casualty    casualty area and expectation from surviving fragments; SpaceCDF screen
  collision   flux x area x time, Poisson probability, flux calibration
  rules       rule sets (ISED, ESA, IADC, FCC as data) and their evaluation; imported
              DAS/DRAMA results
  cases       YAML case files -> results, NUMBERS rows, evidence table
  methods     validation status of each method
  cli         ``c2o-compliance`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_compliance"

from . import _core  # noqa: F401,E402  (locates c2o_core, registers the i18n catalogues)
from .casualty import (casualty_area, casualty_expectation, fragment_casualty_area,  # noqa: E402
                       impact_energy, mean_projected_area, population_density)
from .collision import (cross_section, expected_impacts, flux_from_reference,  # noqa: E402
                        flux_from_spatial_density, probability)
from .disposal import perigee_lowering_dv  # noqa: E402
from .lifetime import (SolarCycle, density_fn, lifetime_circular, lifetime_eccentric,  # noqa: E402
                       probabilistic_lifetime)
from .lifetime import lifetime as orbital_lifetime  # noqa: E402  (the module keeps the name "lifetime")
from .rules import evaluate, load_evidence, load_rules  # noqa: E402

__all__ = ["casualty_area", "casualty_expectation", "fragment_casualty_area", "impact_energy",
           "mean_projected_area", "population_density", "cross_section", "expected_impacts",
           "flux_from_reference", "flux_from_spatial_density", "probability", "perigee_lowering_dv",
           "SolarCycle", "density_fn", "orbital_lifetime", "lifetime_circular", "lifetime_eccentric",
           "probabilistic_lifetime", "evaluate", "load_evidence", "load_rules", "__version__"]
