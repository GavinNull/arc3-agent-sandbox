"""Replay recorded actions against the offline simulator and diff every step.
Implements methodology rule #2: full-history replay, exact match required.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv
from scratch import sim


def real_state_from_grid(grid, col_split=32):
    cells = sim.block_cells(grid)
    left = [c for c in cells if c[1] < col_split]
    right = [c for c in cells if c[1] >= col_split]
    lt, lbot, ll, lright = sim.block_bbox(left)
    rt, rbot, rl, rright = sim.block_bbox(right)
    return (lt, ll, lbot - lt + 1, lright - ll + 1,
            rt, rl, rbot - rt + 1, rright - rl + 1)


def run_replay(actions):
    grid0 = sim.load_grid()
    walls = sim.wall_mask(grid0)
    walls_left = walls
    walls_right = walls

    f = gridenv.reset()
    state = real_state_from_grid(f.grids[-1])
    mismatches = []
    for i, act in enumerate(actions):
        pred = sim.apply_action(state, walls_left, walls_right, act)
        f = gridenv.step(act)
        actual = real_state_from_grid(f.grids[-1])
        if pred != actual:
            mismatches.append({"step": i, "action": act, "predicted": pred,
                                "actual": actual, "state_before": state})
        state = actual
        if f.state != "NOT_FINISHED":
            print("terminal state reached:", f.state, "levels_completed", f.levels_completed)
            break
    return mismatches, state, f


if __name__ == "__main__":
    actions = ["ACTION1"] * 8 + ["ACTION2"] * 8 + ["ACTION3"] * 8 + ["ACTION4"] * 8
    mism, final_state, f = run_replay(actions)
    print("mismatches:", len(mism))
    for m in mism[:10]:
        print(m)
    print("final sim-vs-real state:", final_state)
