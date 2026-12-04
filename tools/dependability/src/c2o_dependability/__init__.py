"""c2o_dependability: dependability analyses for volume D4 and the S-volumes (tool T13, MIT).

Modules
  life        life laws (exponential, Weibull, lognormal), k-of-n, cold standby (closed form
              and Markov chain), success run, chi-square bound, Arrhenius factor
  rates       failure-rate tables in the SpaceCDF format (design/configs/reliability_rates.yaml)
  rbd         reliability block diagrams: R(t), MTTF, importance, Monte Carlo, uncertainty
  fta         fault trees: minimal cut sets, exact / rare-event / MCUB, importance; RBD -> tree
  fmeca       ECSS-Q-ST-30-02C worksheet scoring, critical items, EOSAT-1 detection traceability
  partscount  parts-count prediction with a source per row
  derate      stress ratios against EEE-INST-002 / ECSS-Q-ST-30-11C Rev.2 tables
  cases       YAML case files -> results, NUMBERS rows and pass/fail checks
  methods     which benchmark covers which method ("engineering estimate" otherwise)
  cli         ``c2o-dependability`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_dependability"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .derate import check_stress, load_table, minimum_rating  # noqa: E402
from .fmeca import pn_of, scheme, sn_of, score_rows  # noqa: E402
from .fta import FaultTree, Gate, analyse, cut_sets, from_rbd, top_exact  # noqa: E402
from .life import (Life, fit_to_lambda, lambda_to_fit, r_cold_pair, r_k_of_n, r_k_of_n_general,  # noqa: E402
                   r_standby_markov, success_run_n)
from .partscount import parse_rows as parts_rows  # noqa: E402
from .rates import RateTable  # noqa: E402
from .rbd import Block, build, importance, monte_carlo, mttf  # noqa: E402
from .rbd import R as rbd_R  # noqa: E402

__all__ = ["check_stress", "load_table", "minimum_rating", "pn_of", "scheme", "sn_of", "score_rows",
           "FaultTree", "Gate", "analyse", "cut_sets", "from_rbd", "top_exact", "Life", "fit_to_lambda",
           "lambda_to_fit", "r_cold_pair", "r_k_of_n", "r_k_of_n_general", "r_standby_markov",
           "success_run_n", "parts_rows", "RateTable", "Block", "build", "importance", "monte_carlo",
           "mttf", "rbd_R", "__version__"]
