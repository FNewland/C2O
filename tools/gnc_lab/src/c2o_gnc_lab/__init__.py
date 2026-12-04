"""c2o_gnc_lab: attitude and orbit determination and control software design and test
(tool T24, MIT; owner volumes S4 and S5).

Modules
  quat        quaternion algebra in the simulator's convention (scalar last, inertial -> body)
  wahba       TRIAD, q-method, QUEST, SVD, covariance, quaternion averaging, Monte Carlo
  mekf        multiplicative EKF with gyro bias; single-axis Riccati steady state; NEES
  magcal      attitude-independent magnetometer bias (and scale) calibration
  control     PD loop design numbers, B-dot, cross-product momentum dump, wheel allocation
  dynamics    closed-loop rigid body with wheels, environment (adcsbud), sensors, estimator
  montecarlo  seeded campaigns (SeedSequence child seeds) and statistics
  verify      requirement verification against S4 pointing budgets through adcsbud
  od          batch least squares and EKF orbit determination (GNSS, two-way range)
  manoeuvre   semi-major-axis correction plan and the hand-off file for T9 dvbud
  export      aocs.yaml overlay the EOSAT-1 simulator can load
  sil         software-in-the-loop route against the simulator (separate process)
  cases       YAML case files -> results, NUMBERS rows, checks
  cli         ``c2o-gnc_lab`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_gnc_lab"

from . import _core  # noqa: F401,E402  (locates c2o_core and c2o_adcsbud)
from .control import (bdot_closed_form, desat_planar, loop_design, pd_gains)  # noqa: E402
from .mekf import MEKF, GyroModel, steady_state_axis  # noqa: E402
from .od import batch, ekf, gauss_newton, propagate  # noqa: E402
from .quat import dcm, from_dcm, qmul  # noqa: E402
from .wahba import covariance, q_method, quest, svd_method, triad  # noqa: E402

__all__ = ["bdot_closed_form", "desat_planar", "loop_design", "pd_gains", "MEKF", "GyroModel",
           "steady_state_axis", "batch", "ekf", "gauss_newton", "propagate", "dcm", "from_dcm",
           "qmul", "covariance", "q_method", "quest", "svd_method", "triad", "__version__"]
