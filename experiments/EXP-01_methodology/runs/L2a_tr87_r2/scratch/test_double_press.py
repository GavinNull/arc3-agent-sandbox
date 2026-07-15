"""Discriminating test: is ACTION1 a TOGGLE (self-inverse) of its mask, or
does it SET the mask to a fixed target pattern (idempotent)? Press ACTION1
twice in a row (no ACTION2 between) at slot 1 and see whether the second
press produces the same diff as the first (toggle) or zero diff (idempotent
set)."""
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
print("reset: slot", find_highlight_slot(prev))

seq = ["ACTION4", "ACTION1", "ACTION1", "ACTION1"]
for action in seq:
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    new = f2.grids[-1]
    d = diff_grids(prev, new)
    print(f"{action}: ndiffs={len(d)} action_count={f2.action_count} slot={find_highlight_slot(new)}")
    for r, c, a, b in d:
        if r != 63:
            print(f"    ({r},{c}): {a}->{b}")
    prev = new
