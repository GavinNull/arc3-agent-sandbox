"""Drive the left block to a target tile position, one real action at a time,
re-planning from the actual observed position after every step (robust to
any external interference). Right block moves along for free (mirrored
controls assumed, not required for correctness since we only steer by L).
"""
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from send import send
import sim2

ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]


def read_state(resp):
    g = resp["grid"]
    cells = [(r, c) for r, row in enumerate(g) for c, v in enumerate(row) if v == 10]
    left = [c for c in cells if c[1] < 32]
    right = [c for c in cells if c[1] >= 32]
    def tl(pts):
        rs = [p[0] for p in pts]; cs = [p[1] for p in pts]
        return (min(rs), min(cs))
    return tl(left), tl(right)


def plan(grid, start, h, w, wallcolor, target):
    seen = {start}
    q = deque([(start, [])])
    while q:
        pos, path = q.popleft()
        if pos == target:
            return path
        for a in ACTIONS:
            d = sim2.MOVES[a]
            np_ = sim2.step_block(grid, pos, d, h, w, wallcolor)
            if np_ != pos and np_ not in seen:
                seen.add(np_)
                q.append((np_, path + [a]))
    return None


def main(target_left, max_steps=60):
    grid = sim2.load_grid()
    resp = send("step", "ACTION5")
    posL, posR = read_state(resp)
    print("start", posL, posR, "target", target_left)
    steps = 0
    while posL != target_left and steps < max_steps:
        path = plan(grid, posL, 4, 4, 6, target_left)
        if not path:
            print("NO PATH from", posL)
            return
        act = path[0]
        resp = send("step", act)
        steps += 1
        newL, newR = read_state(resp)
        print(steps, act, "->", newL, newR, resp["state"], resp["levels_completed"], resp["action_count"])
        if resp["state"] != "NOT_FINISHED":
            print("TERMINAL", resp["state"], resp["levels_completed"])
            return
        posL, posR = newL, newR


if __name__ == "__main__":
    main((22, 18))
