"""Reset and run a small verified sequence of actions, recording each transition
via record_transition (rule 3). Keeps prints compact (diff summaries only)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids

f = gridenv.reset()
prev = f.grids[-1]
print("reset: state", f.state, "levels_completed", f.levels_completed, "avail", f.available_actions)

seq = ["ACTION3", "ACTION3", "ACTION4", "ACTION4", "ACTION4", "ACTION1", "ACTION2", "ACTION1"]
for action in seq:
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    new = f2.grids[-1]
    d = diff_grids(prev, new)
    print(f"{action}: state={f2.state} avail={f2.available_actions} ndiffs={len(d)} action_count={f2.action_count}")
    prev = new
