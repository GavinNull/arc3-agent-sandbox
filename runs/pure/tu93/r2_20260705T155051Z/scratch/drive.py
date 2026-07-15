import gridenv, sys

# List of actions to replay from scratch. Edit this list and rerun.
ACTIONS = [
    "ACTION4",
]

def show(g, y0, y1):
    for y in range(y0, y1):
        print(y, ''.join(str(c) if c else '.' for c in g[y]))

f = gridenv.reset()
for a in ACTIONS:
    if isinstance(a, tuple):
        f = gridenv.step(a[0], x=a[1], y=a[2])
    else:
        f = gridenv.step(a)

print("state", f.state, "count", f.action_count, "avail", f.available_actions)
print("levels_completed", f.levels_completed, "win_levels", f.win_levels)
show(f.grids[-1], 14, 48)
