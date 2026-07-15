"""Test H2: does toggling each slot's box to its alternate state (via one
ACTION1 press) trigger level completion, either individually or when all
5 slots are left in the toggled state simultaneously?
Single process (reset+step must share process). Records every real
transition to history.jsonl. Aborts and reports immediately if
levels_completed increases or state != NOT_FINISHED.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot, predict_shift, predict_toggle

f = gridenv.reset()
prev = f.grids[-1]
count = f.action_count
print("reset:", f.state, f.levels_completed, f.available_actions, "slot=", find_highlight_slot(prev))

def do(action):
    global prev, count, f
    predicted = None
    if action == "ACTION4":
        predicted = predict_shift(prev, +1, count + 1)
    elif action in ("ACTION1", "ACTION2"):
        predicted = predict_toggle(prev, count + 1)
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    count = f2.action_count
    f = f2
    new = f2.grids[-1]
    if predicted is not None:
        d = diff_grids(predicted, new)
        if d:
            print(f"  !! MODEL MISMATCH after {action}: {len(d)} cells differ -- ABORT")
            for r,c,pv,av in d[:10]:
                print("     ", r, c, pv, av)
            raise SystemExit(1)
    slot = find_highlight_slot(new)
    print(f"{action}: state={f2.state} levels_completed={f2.levels_completed} "
          f"action_count={f2.action_count} slot={slot}")
    prev = new
    if f2.state != "NOT_FINISHED" or f2.levels_completed > 0:
        print("*** SIGNAL: state or levels_completed changed! ***")
        raise SystemExit(0)
    return f2

# Step 1: toggle each slot individually to its alternate state, check, then
# revert with ACTION2 before moving to next slot (isolate single-slot effect).
for i in range(5):
    do("ACTION1")   # toggle to alternate
    do("ACTION2")   # revert back to original (safe baseline)
    if i < 4:
        do("ACTION4")  # move to next slot

print("-- individual single-slot toggles: no signal. Now leaving all 5 toggled simultaneously --")

# Step 2: go back to slot0 and toggle all 5 slots to alternate state, leaving
# them toggled (no revert), checking after each and especially after the 5th.
# We are currently at slot4 (after loop above ends at slot4, reverted).
# Move back to slot0 first.
for _ in range(4):
    do("ACTION4")  # slot4->0->1->2->3->4 wraps; from slot4, +1 four times = slot4->0->1->2->3
# now should be slot3; one more to get to slot0
do("ACTION4")
print("now at slot (expect 0):", find_highlight_slot(prev))

for i in range(5):
    do("ACTION1")  # toggle this slot, leave toggled
    if i < 4:
        do("ACTION4")

print("-- all 5 slots toggled simultaneously: no signal (state stayed NOT_FINISHED) --")
print("final state:", f.state, "levels_completed:", f.levels_completed, "action_count:", f.action_count)
