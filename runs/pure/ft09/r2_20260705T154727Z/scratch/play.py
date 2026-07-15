import gridenv

def show(f, label=""):
    print(f"--- {label} state={f.state} actions={f.action_count} avail={f.available_actions} levels={f.levels_completed}/{f.win_levels} nframes={len(f.grids)}")

def diff(g1, g2, label=""):
    cells = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                cells.append((r,c,g1[r][c],g2[r][c]))
    print(f"diff {label}: {len(cells)} cells changed")
    if cells:
        rs = [c[0] for c in cells]; cs=[c[1] for c in cells]
        print("  rows", min(rs), max(rs), "cols", min(cs), max(cs))
        print("  sample", cells[:10])

ACTIONS = [
    ("ACTION6", 3, 3),
    ("ACTION6", 10, 10),
    ("ACTION6", 20, 20),
]

f = gridenv.reset()
show(f, "reset")
prev = f.grids[-1]
for a, x, y in ACTIONS:
    f = gridenv.step(a, x=x, y=y)
    show(f, f"{a} x={x} y={y}")
    cur = f.grids[-1]
    diff(prev, cur, f"{a} x={x} y={y}")
    prev = cur
