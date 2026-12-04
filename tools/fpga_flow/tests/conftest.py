import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))
sys.path.insert(0, str(HERE))   # fpga_flow_testutil
