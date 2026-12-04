"""c2o_fe_bridge: scripted open FE route for volume S1 (tool T4 of tools/TOOL_MAP.md, MIT).

Geometry (a Gmsh script, or CadQuery -> STEP) -> Gmsh mesh -> CalculiX deck -> ``ccx`` ->
parsed frequencies, effective masses, displacements, reactions and stresses -> checks,
random response, margins of safety through the T3 factor sets -> comparison with the T3
hand estimates. Gmsh and CalculiX (GPL) run only as external programs.

Modules
  programs     find and run gmsh and ccx (through c2o_core.external)
  geo          Gmsh .geo scripts (plate, beam, solid bar, 6U box, STEP shells)
  mesh         MSH 2.2 reader, Gmsh -> CalculiX node orders
  deck         CalculiX keyword writers
  results      .dat and .frd readers, von Mises
  closed_form  the closed forms the FE results are checked against
  models       plate, cantilever and solid-bar benchmark models
  frame        the 6U primary-structure shell model, checks, random and stress post-processing
  cad          CadQuery front end (optional extra): mid-surface and solid STEP files
  cases        YAML case files -> results, NUMBERS rows and checks
  validation   benchmarks and method status
  cli          ``c2o-fe_bridge`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_fe_bridge"

from . import _core  # noqa: F401,E402  (locates c2o_core and c2o_struct)
from .frame import FrameModel, Shell, Unit, base_random, limit_von_mises  # noqa: E402
from .mesh import Mesh, read_msh22  # noqa: E402
from .models import bar_modes, cantilever, plate  # noqa: E402
from .programs import have_fe, versions  # noqa: E402
from .results import frequencies, von_mises  # noqa: E402

__all__ = ["FrameModel", "Shell", "Unit", "base_random", "limit_von_mises", "Mesh", "read_msh22",
           "bar_modes", "cantilever", "plate", "have_fe", "versions", "frequencies", "von_mises",
           "__version__"]
