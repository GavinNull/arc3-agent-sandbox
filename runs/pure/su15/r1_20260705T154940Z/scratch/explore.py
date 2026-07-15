import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def summarize_grid(g):
    vals = {}
    for row in g:
        for v in row:
            vals[v] = vals.get(v, 0) + 1
    return vals

f = gridenv.reset()
print("STATE", f.state, "levels_completed", f.levels_completed, "win_levels", f.win_levels)
print("available_actions", f.available_actions)
print("num grids in this frame", len(f.grids))
g = f.grids[-1]
print("grid size", len(g), len(g[0]))
print("value counts", summarize_grid(g))

# print grid compactly
for row in g:
    print("".join(str(v) if v!=0 else "." for v in row))
