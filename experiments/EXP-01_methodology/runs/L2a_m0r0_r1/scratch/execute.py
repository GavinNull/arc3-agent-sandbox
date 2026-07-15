"""Execute a planned action list against the real server, verifying after each
step that the resulting block positions match the simulator's prediction.
Stops immediately on mismatch (methodology rule 4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from send import send
from sim import simulate, MOVES


def block_positions(grid):
    pts = [(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v == 10]
    left = [p for p in pts if p[1] < 32]
    right = [p for p in pts if p[1] >= 32]
    return (min(left), min(right))


def main(actions, startL, startR):
    predicted = simulate(actions, startL, startR)
    for i, a in enumerate(actions, start=1):
        resp = send("step", a)
        grid = resp.pop("grid")
        actual = block_positions(grid)
        expected = predicted[i]
        state = resp["state"]
        lvl = resp["levels_completed"]
        ok = actual == expected
        print(f"[{i}/{len(actions)}] {a} actual={actual} expected={expected} "
              f"match={ok} state={state} levels_completed={lvl}")
        if state != "NOT_FINISHED":
            print("STATE CHANGED ->", state)
            return
        if not ok:
            print("MISMATCH -- stopping execution for re-analysis")
            return


if __name__ == "__main__":
    startL = tuple(map(int, sys.argv[1].split(",")))
    startR = tuple(map(int, sys.argv[2].split(",")))
    actions = sys.argv[3:]
    main(actions, startL, startR)
