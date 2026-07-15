import gridenv
from scratch.solver import special, bbox, find_goal, bfs_path
f = gridenv.reset()
grid = f.grids[-1]
sp = special(grid)
bb = bbox(sp[12])
print("bb", bb)
print("9 pts", sp[9])
gc = find_goal(sp, bb)
print("goal comp", gc)
