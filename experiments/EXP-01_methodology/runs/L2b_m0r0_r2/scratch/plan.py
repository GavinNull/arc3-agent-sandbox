"""BFS in the verified model over ACTION1-4 to find reachable block positions,
and to look for a path towards row 0 / row 63 (or wherever the goal might be).
"""
from __future__ import annotations
import json
import sys
from collections import deque
from pathlib import Path

SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import model  # noqa


def state_key(grid):
    blocks = model.find_blocks(grid)
    return tuple(sorted(blocks))


def bfs(start_grid, max_states=200000):
    start_key = state_key(start_grid)
    seen = {start_key: (None, None)}  # key -> (prev_key, action)
    grids = {start_key: start_grid}
    q = deque([start_key])
    actions = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]
    while q and len(seen) < max_states:
        k = q.popleft()
        g = grids[k]
        for a in actions:
            ng = model.predict_move(g, a)
            nk = state_key(ng)
            if nk not in seen:
                seen[nk] = (k, a)
                grids[nk] = ng
                q.append(nk)
    return seen, grids


def path_to(seen, target_key):
    if target_key not in seen:
        return None
    path = []
    k = target_key
    while seen[k][0] is not None:
        path.append(seen[k][1])
        k = seen[k][0]
    path.reverse()
    return path


if __name__ == "__main__":
    g0 = model.load_state(sys.argv[1] if len(sys.argv) > 1 else "f4c3128b01bd6269")
    seen, grids = bfs(g0)
    print("total reachable block-position states:", len(seen))
    bad = [k for k in seen if len(k) != 2]
    print("malformed states (not exactly 2 blocks):", len(bad))
    if bad:
        for k in bad[:5]:
            prevk, a = seen[k]
            print("  bad key:", k, "reached via", a, "from", prevk)
        # don't crash; just filter them out for the range report
    keys = [k for k in seen if len(k) == 2]
    rows1 = sorted(set(k[0][0] for k in keys))
    cols1 = sorted(set(k[0][1] for k in keys))
    rows2 = sorted(set(k[1][0] for k in keys))
    cols2 = sorted(set(k[1][1] for k in keys))
    print("block1 rows range:", rows1[0], rows1[-1], "cols range:", cols1[0], cols1[-1])
    print("block2 rows range:", rows2[0], rows2[-1], "cols range:", cols2[0], cols2[-1])
    # look for state where block1 at row 0 or row 59 (since block is 5 tall, max row = 59)
    top_states = [k for k in keys if any(b[0] == 0 for b in k)]
    bot_states = [k for k in keys if any(b[0] == 59 for b in k)]
    print("num states with a block touching top row:", len(top_states))
    print("num states with a block touching bottom row (r=59):", len(bot_states))
    if top_states:
        p = path_to(seen, top_states[0])
        print("path to top state", top_states[0], ":", p)
    if bot_states:
        p = path_to(seen, bot_states[0])
        print("path to bottom state", bot_states[0], ":", p)
