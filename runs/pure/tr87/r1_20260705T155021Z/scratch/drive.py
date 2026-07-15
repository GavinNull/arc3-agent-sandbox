import sys, json
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r1_20260705T155021Z")
import gridenv

def show(f, tag=""):
    print(f"--{tag}-- state={f.state} lvl={f.levels_completed}/{f.win_levels} actions={f.available_actions} count={f.action_count}")

def diffgrid(g1, g2):
    diffs=[]
    for r in range(64):
        for c in range(64):
            if g1[r][c]!=g2[r][c]:
                diffs.append((r,c,g1[r][c],g2[r][c]))
    return diffs

f = gridenv.reset()
show(f, "reset")
prev = f.grids[-1]

cmds = sys.argv[1:]
for cmd in cmds:
    parts = cmd.split(",")
    act = parts[0]
    if act == "RESET":
        f = gridenv.reset()
    elif len(parts) == 3:
        f = gridenv.step(act, x=int(parts[1]), y=int(parts[2]))
    else:
        f = gridenv.step(act)
    show(f, cmd)
    cur = f.grids[-1]
    d = diffgrid(prev, cur)
    print(f"  diffs: {len(d)}")
    if 0 < len(d) <= 40:
        for x in d:
            print("   ", x)
    prev = cur
    if f.state != "NOT_FINISHED":
        print("GAME ENDED:", f.state)
        break
