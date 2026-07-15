import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import gridenv

OPP = {'ACTION1':'ACTION2','ACTION2':'ACTION1','ACTION3':'ACTION4','ACTION4':'ACTION3'}
DIRS = ['ACTION1','ACTION2','ACTION3','ACTION4']

def find_player(g):
    # player is the 9-blob not in the fixed decorative regions (top icon rows0-6, goal box rows48-56 cols42-52, bottom row63)
    pts=[(r,c) for r in range(7,48) for c in range(64) if g[r][c]==9]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs), min(cs))

f = gridenv.reset()
pos = find_player(f.grids[-1])
print('start pos', pos, 'state', f.state)

visited = set()
visited.add(pos)
stack = []  # list of actions taken to backtrack

def try_move(a):
    global pos
    f = gridenv.step(a)
    newpos = find_player(f.grids[-1])
    moved = (newpos != pos and newpos is not None)
    if moved:
        pos = newpos
    return f, moved

log = []
budget = 250
count = 0
def dfs():
    global count
    if count >= budget:
        return False
    for a in DIRS:
        if count >= budget: return False
        f, moved = try_move(a)
        count += 1
        log.append((a, moved, pos, f.state))
        if f.state == 'WIN':
            return True
        if moved:
            if pos in visited:
                # already seen, backtrack
                f2, moved2 = try_move(OPP[a])
                count += 1
                log.append((OPP[a], moved2, pos, f2.state))
                continue
            visited.add(pos)
            if dfs():
                return True
            # backtrack
            f2, moved2 = try_move(OPP[a])
            count += 1
            log.append((OPP[a], moved2, pos, f2.state))
    return False

result = dfs()
print('result WIN?', result, 'count', count, 'final pos', pos)
for l in log[-40:]:
    print(l)
