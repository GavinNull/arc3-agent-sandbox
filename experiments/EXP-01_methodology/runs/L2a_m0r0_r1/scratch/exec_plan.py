"""Execute a planned action sequence against the live server, verifying each
step's resulting block position against the offline sim prediction. Stop
immediately (per methodology rule 4/5) on any mismatch or terminal state.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from send import send
import sim

PLAN = ['ACTION1', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1',
        'ACTION1', 'ACTION1', 'ACTION1', 'ACTION4', 'ACTION1', 'ACTION4', 'ACTION4',
        'ACTION4', 'ACTION4', 'ACTION1', 'ACTION1', 'ACTION1']


def block_pos(grid, cmin, cmax):
    cells = [(r, c) for r, row in enumerate(grid) for c in range(cmin, cmax) if row[c] == 10]
    rs = [p[0] for p in cells]
    cs = [p[1] for p in cells]
    return (min(rs), min(cs))


def main():
    posL, posR = (49, 19), (49, 39)
    for i, act in enumerate(PLAN):
        dL = sim.MOVES[act]
        dR = (dL[0], -dL[1])
        predL = sim.step_block(posL, dL, 11)
        predR = sim.step_block(posR, dR, 12)

        resp = send("step", act)
        grid = resp["grid"]
        actL = block_pos(grid, 0, 32)
        actR = block_pos(grid, 32, 64)

        print(i, act, "state=", resp["state"], "lvl=", resp["levels_completed"],
              "predL", predL, "actL", actL, "predR", predR, "actR", actR,
              "action_count", resp["action_count"])

        if resp["state"] != "NOT_FINISHED":
            print(">>> TERMINAL:", resp["state"], resp["levels_completed"])
            return
        if (predL, predR) != (actL, actR):
            print(">>> MODEL MISMATCH -- stopping per methodology rule 5")
            return
        posL, posR = actL, actR


if __name__ == "__main__":
    main()
