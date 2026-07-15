import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find_val(g, val):
    return [(r,c) for r in range(64) for c in range(64) if g[r][c]==val]

f = gridenv.reset()
g = f.grids[-1]
print("9s bbox", min(find_val(g,9)), max(find_val(g,9)))

for (x,y) in [(48,15),(45,12),(52,17),(46,19)]:
    f = gridenv.step("ACTION6", x=x, y=y)
    g = f.grids[-1]
    nines = find_val(g,9)
    if nines:
        rs = [p[0] for p in nines]; cs=[p[1] for p in nines]
        print(f"click ({x},{y}) -> 9bbox rows {min(rs)}-{max(rs)} cols {min(cs)}-{max(cs)} state {f.state}")
    else:
        print("no 9s found", f.state)
