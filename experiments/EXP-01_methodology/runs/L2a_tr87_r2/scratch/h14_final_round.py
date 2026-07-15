"""Final round of hypothesis tests:
1. All 5 slots set to idx1 simultaneously (cheap: 5 ACTION1 presses + nav).
2. Reset-to-reset variation check (call reset 3x, compare initial grid,
   highlighted slot, and Frame fields each time).
5. Inspect all Frame fields for anything beyond the documented ones.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot, SLOT_STARTS

print("=== Part 5: Frame fields ===")
f = gridenv.reset()
print("dataclass fields:", list(vars(f).keys()))
print("win_levels:", f.win_levels, "levels_completed:", f.levels_completed)

print("\n=== Part 2: reset-to-reset variation (3x) ===")
snapshots = []
for i in range(3):
    fr = gridenv.reset()
    g = fr.grids[-1]
    slot = find_highlight_slot(g)
    # hash a few key regions to compare quickly without dumping full grids
    key_region = tuple(tuple(row) for row in [r[14:49] for r in g[40:47]])  # wide block
    legend_region = tuple(tuple(row) for row in [r[12:52] for r in g[4:29]])  # all legend
    snapshots.append((slot, hash(key_region), hash(legend_region), fr.action_count, fr.levels_completed))
    print(f"reset {i}: slot={slot} wide_hash={hash(key_region)} legend_hash={hash(legend_region)} "
          f"count={fr.action_count} levels_completed={fr.levels_completed}")

all_same = len(set(snapshots)) == 1
print("All resets identical (deterministic, not randomized per attempt)?", all_same)

print("\n=== Part 1: all 5 slots set to idx1 simultaneously ===")
f = gridenv.reset()
prev = f.grids[-1]
print("reset slot=", find_highlight_slot(prev), "levels_completed=", f.levels_completed)

def step(action):
    global prev, f
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    prev = f2.grids[-1]
    f = f2
    return f2

for i in range(5):
    if i > 0:
        step("ACTION4")
    step("ACTION1")
    print(f"slot{i} -> idx1: count={f.action_count} levels_completed={f.levels_completed} state={f.state}")

print("Final (all 5 slots at idx1):", f.state, f.levels_completed, f.action_count)
