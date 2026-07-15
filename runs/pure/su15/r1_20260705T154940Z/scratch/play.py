import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def show(g):
    for row in g:
        print("".join(str(v) if v!=0 else "." for v in row))

def diff(g1, g2):
    changes = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                changes.append((r,c,g1[r][c],g2[r][c]))
    return changes

f = gridenv.reset()
print("RESET STATE", f.state, f.available_actions, f.action_count)
g0 = f.grids[-1]

f = gridenv.step("ACTION6", x=50, y=15)
print("STEP1 STATE", f.state, f.available_actions, f.action_count)
g1 = f.grids[-1]
d = diff(g0, g1)
print("num changes", len(d))
print(d[:50])
