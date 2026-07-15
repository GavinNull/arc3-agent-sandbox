"""Single-process run: reset, then navigate through slots 2,3,4 and capture
their ACTION1/ACTION2 toggle masks. gridenv requires reset() to be called in
the SAME process before step() (state is not shared across processes), so
this must all happen in one script."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot

f = gridenv.reset()
prev = f.grids[-1]
print("reset: state", f.state, "levels_completed", f.levels_completed,
      "avail", f.available_actions, "highlight_slot", find_highlight_slot(prev))

# From slot0, go to slot1 (ACTION4 x1), slot2 (x1 more), slot3, slot4,
# toggling ACTION1/ACTION2 at each of slot2/3/4 to capture their masks.
seq = [
    "ACTION4",              # slot0 -> slot1
    "ACTION4",              # slot1 -> slot2
    "ACTION1", "ACTION2",   # capture slot2 mask
    "ACTION4",              # slot2 -> slot3
    "ACTION1", "ACTION2",   # capture slot3 mask
    "ACTION4",              # slot3 -> slot4
    "ACTION1", "ACTION2",   # capture slot4 mask
]

for action in seq:
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    new = f2.grids[-1]
    d = diff_grids(prev, new)
    slot = find_highlight_slot(new)
    print(f"{action}: state={f2.state} levels_completed={f2.levels_completed} "
          f"avail={f2.available_actions} ndiffs={len(d)} action_count={f2.action_count} "
          f"highlight_slot={slot}")
    prev = new
