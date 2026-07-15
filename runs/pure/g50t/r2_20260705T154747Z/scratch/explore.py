import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv, numpy as np

def playerbbox(g):
    g=np.array(g)
    ys,xs = np.where(g==9)
    mask = (ys>=6)&(ys<48)
    ys,xs=ys[mask],xs[mask]
    if len(ys)==0: return None
    return (int(ys.min()),int(ys.max()),int(xs.min()),int(xs.max()))

opp = {1:2,2:1,3:4,4:3}
names = {1:'ACTION1',2:'ACTION2',3:'ACTION3',4:'ACTION4'}

f = gridenv.reset()
pos = playerbbox(f.grids[-1])
visited = set()
visited.add(pos)
print("start", pos, f.state)

def node_of(bbox):
    return (bbox[0], bbox[2])

path_log=[]
stack=[]

def dfs(depth):
    global f
    cur = playerbbox(f.grids[-1])
    if f.state != "NOT_FINISHED":
        return True
    if cur[0] >= 45 and cur[2] >= 40:
        print("REACHED GOAL AREA", cur)
        return True
    for a in [2,4,1,3]:
        before = cur
        f = gridenv.step(names[a])
        after = playerbbox(f.grids[-1])
        if f.state != "NOT_FINISHED":
            print("STATE CHANGED", f.state, after)
            return True
        if after != before and after not in visited:
            visited.add(after)
            path_log.append(names[a])
            print(depth, names[a], "->", after)
            if dfs(depth+1):
                return True
            # backtrack
            f2 = gridenv.step(names[opp[a]])
            back = playerbbox(f2.grids[-1])
            path_log.append(names[opp[a]])
            f = f2
        elif after != before:
            # moved to visited node, move back
            f2 = gridenv.step(names[opp[a]])
            f = f2
    return False

result = dfs(0)
print("DONE", result, f.state, playerbbox(f.grids[-1]))
print("action_count", f.action_count)
