"""Capture the full 7-template cycle for all 5 slots. Navigate slot0->1->
2->3->4 (ACTION4 each), and at each slot press ACTION1 x7 to capture all 7
template states (verifying idx7==idx0). Records every real transition.
Writes captured templates to scratch/templates.json for reuse by predict.py
and later matching scripts."""
from __future__ import annotations
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot, SLOT_STARTS

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

f = gridenv.reset()
prev = f.grids[-1]
print("reset count=", f.action_count, "slot=", find_highlight_slot(prev))

all_templates = {}

for slot_idx, s in enumerate(SLOT_STARTS):
    if slot_idx > 0:
        f2 = gridenv.step("ACTION4")
        record_transition(prev, "ACTION4", None, None, f2)
        prev = f2.grids[-1]
        cur = find_highlight_slot(prev)
        assert cur == slot_idx, (cur, slot_idx)
        print(f"navigated to slot{slot_idx}, count={f2.action_count}")

    templates = [block(prev, 51, s, 7, 5)]
    for i in range(7):
        f2 = gridenv.step("ACTION1")
        record_transition(prev, "ACTION1", None, None, f2)
        new = f2.grids[-1]
        templates.append(block(new, 51, s, 7, 5))
        prev = new
        if f2.state != "NOT_FINISHED" or f2.levels_completed > 0:
            print(f"*** SIGNAL at slot{slot_idx} press{i+1}: state={f2.state} "
                  f"levels_completed={f2.levels_completed} ***")
    ok = templates[7] == templates[0]
    print(f"slot{slot_idx}: period-7 confirmed={ok} count={f2.action_count}")
    all_templates[slot_idx] = templates[:7]  # store 0..6 (7 unique states)

out_path = Path(__file__).resolve().parent / "templates.json"
with open(out_path, "w", encoding="utf-8") as fh:
    json.dump(all_templates, fh)
print("saved templates to", out_path)
print("final:", f.state, f.levels_completed, f.action_count)
