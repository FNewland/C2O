"""c2o_pcb: printed circuit board design checks for spacecraft electronics (tool T21, MIT).

Modules
  qty         board units at the boundary (mil, oz copper) on top of c2o_core.units
  copper      IACS resistivity, trace, plane and via resistance, skin depth
  current     trace current capacity: IPC-2221 chart fit, Brooks-Adam fits to IPC-2152 data
  impedance   microstrip (Hammerstad-Jensen, IPC-2141), stripline (Cohn, Wheeler), pairs
  fieldsolve  2-D finite-volume field solver: the independent route for every impedance
  stackup     layer stack, symmetry, reference planes, controlled impedance, KiCad stackup
  powertree   rail budget: corner currents, design current per net, converter losses, trips
  thermal     copper spreading in vacuum, via fields, junction temperature
  derating    ECSS-Q-ST-30-11C Rev.2 and EEE-INST-002 part stress analysis (rules as data)
  netlist     parts and nets -> KiCad netlist, BOM, connectivity checks; SKiDL route
  kicad       .kicad_pro / .kicad_dru / coupon .kicad_pcb writers; kicad-cli as an external program
  gerber      minimal Gerber and Excellon readers (checks of what kicad-cli plotted)
  cases       YAML case files -> results, NUMBERS rows and checks
  cli         ``c2o-pcb`` command line
"""
from __future__ import annotations

__version__ = "0.1.0"
TOOL = "c2o_pcb"

from . import _core  # noqa: F401,E402  (locates c2o_core)
from .copper import resistivity, sheet_resistance, trace_resistance, via_resistance  # noqa: E402
from .current import (brooks_adam_dt, brooks_adam_width, ipc2221_current, ipc2221_width,  # noqa: E402
                      required_width)
from .derating import load_standard, stress_rows  # noqa: E402
from .fieldsolve import solve_line  # noqa: E402
from .impedance import (line_z0, microstrip, microstrip_ipc, solve_width, stripline,  # noqa: E402
                        stripline_asym, stripline_cohn)
from .powertree import Element, Tree  # noqa: E402
from .stackup import Layer, Stackup, solve_controlled  # noqa: E402
from .thermal import plate_fd, radial, via_field  # noqa: E402

__all__ = ["resistivity", "sheet_resistance", "trace_resistance", "via_resistance", "brooks_adam_dt",
           "brooks_adam_width", "ipc2221_current", "ipc2221_width", "required_width", "load_standard",
           "stress_rows", "solve_line", "line_z0", "microstrip", "microstrip_ipc", "solve_width",
           "stripline", "stripline_asym", "stripline_cohn", "Element", "Tree", "Layer", "Stackup",
           "solve_controlled", "plate_fd", "radial", "via_field", "__version__"]
