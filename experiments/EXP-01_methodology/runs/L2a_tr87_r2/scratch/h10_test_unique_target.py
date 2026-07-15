"""Test the strongest lead: legend glyph r4c45 is matched by NO slot except
slot1 (at its idx2 state) -- across ALL 5 slots x 7 states = 35 combos, this
is the only slot-exclusive glyph match found. Hypothesis: idx2 is slot1's
correct/target rotation. Test: from fresh reset (all slots at idx0), move
to slot1, press ACTION1 x2 (idx0->1->2), leave all other slots at idx0,
check for any state/levels_completed change. Cheap (3 real actions)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition
from predict import find_highlight_slot

f = gridenv.reset()
prev = f.grids[-1]
print("reset:", f.state, f.levels_completed, "slot=", find_highlight_slot(prev))

def step(action):
    global prev, f
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    prev = f2.grids[-1]
    f = f2
    print(f"{action}: count={f2.action_count} slot={find_highlight_slot(prev)} "
          f"state={f2.state} levels_completed={f2.levels_completed}")

step("ACTION4")   # slot0 -> slot1
step("ACTION1")   # idx0 -> idx1
step("ACTION1")   # idx1 -> idx2  (matches legend r4c45)
print("Final check: slot1 at idx2 (unique r4c45 match), all others at idx0.")
print("state:", f.state, "levels_completed:", f.levels_completed)
