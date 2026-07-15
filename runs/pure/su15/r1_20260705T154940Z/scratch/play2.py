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
g0 = f.grids[-1]
print("RESET", f.state, f.available_actions)

# try action7 click on same blob
f = gridenv.step("ACTION7", x=50, y=15)
g1 = f.grids[-1]
print("ACTION7 on blob", f.state, f.available_actions, f.action_count)
print(diff(g0,g1)[:50])

# try clicking on the '3' diagonal trail near top e.g. row4 col33 area (the small 1515 marker)
f = gridenv.step("ACTION6", x=35, y=5)
g2 = f.grids[-1]
print("ACTION6 on top marker", f.state, f.available_actions, f.action_count)
print(diff(g1,g2)[:50])

# click on bottom marker area row59 col5
f = gridenv.step("ACTION6", x=5, y=59)
g3 = f.grids[-1]
print("ACTION6 on bottom marker", f.state, f.available_actions, f.action_count)
print(diff(g2,g3)[:50])
