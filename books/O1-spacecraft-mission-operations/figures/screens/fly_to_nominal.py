import os, sys, json, tempfile
sys.path.insert(0, "/home/claude/fnewland/c2o/sim/tests/test_acceptance")
os.environ.setdefault("SMO_DUMP_DIR", tempfile.mkdtemp())
import test_leop_commissioning_flythrough as T
from smo_simulator.engine import SimulationEngine
from smo_simulator.breakpoints import BreakpointManager
eng = SimulationEngine(T.CONFIG_DIR, speed=1.0)
f = T.Flight(eng); eng._override_passes = True; eng.params[0x05FF] = 1
C = T.TestLeopCommissioningFlyThrough()
names = [n for n in T.TestLeopCommissioningFlyThrough.__dict__ if n.startswith("test_")]
for n in names:
    getattr(C, n)(f); print("ok", n, flush=True)
# hold three hours so the trend shows eclipse cycles
f.run(3 * 3600)
print("sc_mode", f.p(0x0001), "soc", f.p(0x0101) if hasattr(f,'p') else None)
st = BreakpointManager(eng).save(name="book_nominal", path=__import__("pathlib").Path("/tmp/flyrun/book_nominal.json"))
print("saved", st.get("name"))
