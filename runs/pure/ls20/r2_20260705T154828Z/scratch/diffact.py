import gridenv, sys

def flat(g):
    return [tuple(row) for row in g]

f = gridenv.reset()
prev = f.grids[-1]
for action in sys.argv[1:]:
    f = gridenv.step(action)
    cur = f.grids[-1]
    diffs = []
    for r in range(64):
        for c in range(64):
            if prev[r][c] != cur[r][c]:
                diffs.append((r,c,prev[r][c],cur[r][c]))
    print(action, "diffs:", len(diffs), diffs[:20])
    prev = cur
print(f.state, f.levels_completed, f.action_count)
