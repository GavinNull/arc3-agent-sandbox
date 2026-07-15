"""Solve current level: read frame, compute plan, execute.

Letters are 5x5 bitmaps identified up to dihedral-8 transforms.
Legend: 6 pairs (a-letter <-> s-letter). 7th letter maps to the remaining one.
Editable banner: 5 slots; ACTION1/2 cycle letter at selector (cycle len 7),
ACTION3 selector left (wrap), ACTION4 right. Win when banner == translated target.
"""
import json, itertools, sys
from pathlib import Path
from send import send

SCR = Path(__file__).resolve().parent
COLS = (15, 22, 29, 36, 43)

def to_grid(res):
    return [[int(ch, 16) for ch in line] for line in res["full"]]

def bitmap(grid, r0, c0, ink):
    return tuple(tuple(1 if grid[r][c] == ink else 0 for c in range(c0, c0+5)) for r in range(r0, r0+5))

def transforms(bm):
    def rot(b): return tuple(tuple(b[4-c][r] for c in range(5)) for r in range(5))
    def mir(b): return tuple(tuple(row[::-1]) for row in b)
    out = []
    b = bm
    for _ in range(4):
        out.append(b); out.append(mir(b))
        b = rot(b)
    return out

def canon(bm):
    return min(transforms(bm))

def parse(grid):
    pairs = []
    for r0 in (5, 14, 23):
        for ca, c7 in ((13, 23), (36, 46)):
            pairs.append((canon(bitmap(grid, r0, ca, 5)), canon(bitmap(grid, r0, c7, 5))))
    target = [canon(bitmap(grid, 41, c, 5)) for c in COLS]
    current = [canon(bitmap(grid, 52, c, 5)) for c in COLS]
    sel = None
    for i, c in enumerate(COLS):
        if grid[48][c] == 0:
            sel = i
    return pairs, target, current, sel

def cur_slot(grid, i):
    return canon(bitmap(grid, 52, COLS[i], 5))

def learn_cycle(res0):
    """Return list of canon glyphs in ACTION1 cycle order, starting at slot-sel current."""
    # done lazily by pressing; not used if CYCLE cached
    raise NotImplementedError

CYCLE_FILE = SCR / "cycle.json"

def load_cycle():
    if CYCLE_FILE.exists():
        return [tuple(tuple(r) for r in g) for g in json.loads(CYCLE_FILE.read_text())]
    return None

def save_cycle(cyc):
    CYCLE_FILE.write_text(json.dumps([[list(r) for r in g] for g in cyc]))

def get_frame():
    return send([["step", "ACTION3", "full"], ["step", "ACTION4", "full"]])[-1]

def solve():
    res = get_frame()  # costs 2 actions but harmless; gets fresh full frame
    grid = to_grid(res)
    pairs, target, current, sel = parse(grid)
    a2s = dict(pairs)
    s_set = set(p[1] for p in pairs)
    cyc = load_cycle()
    if cyc is None:
        # learn cycle by pressing ACTION1 up to 7 times on selector slot
        cyc = [cur_slot(grid, sel)]
        while True:
            r = send([["step", "ACTION1", "full"]])[0]
            g = to_grid(r)
            bm = cur_slot(g, sel)
            if bm == cyc[0]:
                break
            cyc.append(bm)
            if len(bm) > 10: break
        save_cycle(cyc)
        grid = g
        pairs, target, current, sel = parse(grid)
    cyc_index = {g: i for i, g in enumerate(cyc)}
    L = len(cyc)
    # 7th letter mapping
    extra_s = [g for g in cyc if g not in s_set]
    desired = []
    for t in target:
        if t in a2s:
            desired.append(a2s[t])
        else:
            assert len(extra_s) == 1, f"ambiguous 7th letter: {len(extra_s)}"
            desired.append(extra_s[0])
    print("sel", sel)
    print("cur idx", [cyc_index.get(c) for c in current])
    print("des idx", [cyc_index.get(d) for d in desired])
    need = [i for i in range(5) if current[i] != desired[i]]
    if not need:
        print("already solved?")
        return res
    # per-slot press cost (min of forward/backward)
    def presses(i):
        d = (cyc_index[desired[i]] - cyc_index[current[i]]) % L
        return min(d, L - d), d
    # order slots to minimize moves: brute force permutations
    def move_cost(a, b):
        d = (b - a) % 5
        return min(d, 5 - d)
    best = None
    for perm in itertools.permutations(need):
        pos, mv = sel, 0
        for s in perm:
            mv += move_cost(pos, s)
            pos = s
        if best is None or mv < best[0]:
            best = (mv, perm)
    mv, perm = best
    total = mv + sum(presses(i)[0] for i in need)
    print(f"plan: moves={mv} presses={total-mv} total={total} order={perm}")
    # build action list
    acts = []
    pos = sel
    for s in perm:
        d = (s - pos) % 5
        if d <= 2:
            acts += [["step", "ACTION4"]] * d
        else:
            acts += [["step", "ACTION3"]] * (5 - d)
        pos = s
        fwd_cost_bwd = presses(s)
        d2 = fwd_cost_bwd[1]
        if d2 <= L - d2:
            acts += [["step", "ACTION1"]] * d2
        else:
            acts += [["step", "ACTION2"]] * (L - d2)
    acts[-1] = acts[-1] + ["full"]
    results = send(acts, timeout=300)
    final = results[-1]
    print(json.dumps({k: v for k, v in final.items() if k != "full"}))
    return final

if __name__ == "__main__":
    solve()
