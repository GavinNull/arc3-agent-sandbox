import sys, itertools
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r1_20260705T155021Z")
import gridenv

def bracket_col(fr):
    g = fr.grids[-1]
    cols = [c for c in range(64) if g[48][c] == 0]
    return cols[0] if cols else None

rot_map = {
    22: {'g1L': 6},
    15: {'g2R': 1, 'g0L': 2, 'g1R': 5},
    29: {'g2R': 2, 'g0L': 3, 'g1R': 6},
    36: {'g1R': 1, 'g2R': 4, 'g0L': 5},
    43: {'g0L': 0, 'g1R': 3, 'g2R': 6},
}

zone_order = [15, 22, 29, 36, 43]

candidates = ['g0L', 'g1R', 'g2R']
combos = []
for combo in itertools.product(candidates, repeat=4):
    if len(set(combo)) == 3:  # surjective: use all three
        combos.append(combo)

print("num combos", len(combos))

best = None
for combo in combos:
    assign = {15: combo[0], 29: combo[1], 36: combo[2], 43: combo[3], 22: 'g1L'}
    f = gridenv.reset()
    ok = True
    for c0 in zone_order:
        while bracket_col(f) != c0:
            f = gridenv.step('ACTION4')
        need = rot_map[c0][assign[c0]]
        for _ in range(need):
            f = gridenv.step('ACTION1')
        if f.state != 'NOT_FINISHED':
            break
    print(combo, '-> lvl', f.levels_completed, 'state', f.state, 'count', f.action_count)
    if f.levels_completed > 0 or f.state != 'NOT_FINISHED':
        best = (combo, f.state, f.levels_completed)
        print("FOUND", best)
        break

print("DONE", best)
