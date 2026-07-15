"""H3 test: exhaustively visit all 2^5=32 toggle-state combinations of the
5 slot boxes using a single-bit-flip (Gray code) order, so each step is
exactly one ACTION1 press on one slot (flips that slot's box between its
two observed states) preceded by minimal ACTION3/ACTION4 navigation to
reach that slot. After every real step, check f.state/levels_completed;
abort immediately on any signal or any model-prediction mismatch.
Records every real transition to history.jsonl (rule 3). Planning (the
Gray-code order + navigation distances) is computed in-model with zero
real actions (rule 4); only execution below spends real actions.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot, predict_shift, predict_toggle

N = 5

def gray_flip_sequence(n):
    """Yield the bit index flipped at each step i=1..2^n-1 to enumerate all
    2^n combinations via standard reflected Gray code (single flip/step)."""
    seq = []
    for i in range(1, 2 ** n):
        # index of lowest set bit
        b = (i & -i).bit_length() - 1
        seq.append(b)
    return seq

flips = gray_flip_sequence(N)
print("planned flip sequence (slot indices):", flips, "len=", len(flips))

f = gridenv.reset()
prev = f.grids[-1]
count = f.action_count
cur_slot = find_highlight_slot(prev)
print("reset:", f.state, f.levels_completed, "slot=", cur_slot, "count=", count)
assert cur_slot == 0

def real_step(action):
    global prev, count, f
    predicted = None
    if action in ("ACTION3", "ACTION4"):
        delta = -1 if action == "ACTION3" else +1
        predicted = predict_shift(prev, delta, count + 1)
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
            print(f"!! MODEL MISMATCH after {action} (count={count}): {len(d)} cells differ -- ABORT")
            for r, c, pv, av in d[:10]:
                print("   ", r, c, pv, av)
            raise SystemExit(2)
    prev = new
    if f2.state != "NOT_FINISHED" or f2.levels_completed > 0:
        print(f"*** SIGNAL at count={count} after {action}: state={f2.state} "
              f"levels_completed={f2.levels_completed} ***")
        raise SystemExit(0)

toggled = [False] * N  # track parity state for logging only

for step_i, target_slot in enumerate(flips):
    # navigate cur_slot -> target_slot via shortest direction
    diff = (target_slot - cur_slot) % N
    if diff <= N - diff:
        for _ in range(diff):
            real_step("ACTION4")
            cur_slot = (cur_slot + 1) % N
    else:
        for _ in range(N - diff):
            real_step("ACTION3")
            cur_slot = (cur_slot - 1) % N
    assert cur_slot == target_slot, (cur_slot, target_slot)
    real_step("ACTION1")
    toggled[target_slot] = not toggled[target_slot]
    if step_i % 5 == 0:
        print(f"step {step_i}: toggled_state={toggled} count={count} "
              f"levels_completed={f.levels_completed}")

print("Completed full 32-combination sweep, no signal found.")
print("final:", f.state, f.levels_completed, "count=", count)
