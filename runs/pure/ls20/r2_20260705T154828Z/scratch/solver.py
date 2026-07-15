import gridenv
from collections import deque

def special(grid):
    cells = {}
    for r in range(64):
        for c in range(64):
            v = grid[r][c]
            if v not in (3,4,5):
                cells.setdefault(v, []).append((r,c))
    return cells

def bbox(pts):
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

def components(pts):
    ptset = set(pts)
    seen = set()
    comps = []
    RADIUS = 2
    for p in pts:
        if p in seen: continue
        q=deque([p]); seen.add(p); comp=[p]
        while q:
            r,c = q.popleft()
            for dr in range(-RADIUS,RADIUS+1):
                for dc in range(-RADIUS,RADIUS+1):
                    if dr==0 and dc==0: continue
                    np=(r+dr,c+dc)
                    if np in ptset and np not in seen:
                        seen.add(np); comp.append(np); q.append(np)
        comps.append(comp)
    return comps

def find_goal(sp, block_bbox):
    pts9 = sp.get(9, [])
    if not pts9:
        return None
    comps = components(pts9)
    r0,r1,c0,c1 = block_bbox
    best = None
    for comp in comps:
        n = len(comp)
        rs=[p[0] for p in comp]; cs=[p[1] for p in comp]
        if n > 20 or min(rs) > 50:
            continue  # far decorative bar/legend
        if n > 10:
            continue
        # decorative rectangle directly touching spawn block (adjacent rows/cols)
        touches_spawn = (min(rs) <= r1+2 and max(rs) >= r0-2 and min(cs) >= c0-2 and max(cs) <= c1+2 and n >= (r1-r0+1)*(c1-c0+1)*0.8)
        if touches_spawn:
            continue
        if best is None or n < len(best):
            best = comp
    return best

def solve_level(max_actions=200):
    f = gridenv.step("ACTION1", x=None, y=None) if False else None

def bfs_path(grid, start, H, W, goalset):
    def walkable(v): return v != 4
    STEP = 5
    def can_place(r, c):
        if r < 0 or c < 0 or r+H > 64 or c+W > 64: return False
        for rr in range(r, r+H):
            for cc in range(c, c+W):
                if not walkable(grid[rr][cc]):
                    return False
        return True
    visited = {start}
    q = deque([start])
    parent = {}
    target = None
    if can_place(*start):
        footprint = set((rr,cc) for rr in range(start[0], start[0]+H) for cc in range(start[1], start[1]+W))
        if footprint & goalset:
            return []
    while q:
        cur = q.popleft()
        r, c = cur
        for name, (dr, dc) in [("ACTION1",(-STEP,0)),("ACTION2",(STEP,0)),("ACTION3",(0,-STEP)),("ACTION4",(0,STEP))]:
            nr, nc = r+dr, c+dc
            if (nr,nc) not in visited and can_place(nr,nc):
                visited.add((nr,nc))
                parent[(nr,nc)] = (cur, name)
                footprint = set((rr,cc) for rr in range(nr, nr+H) for cc in range(nc, nc+W))
                if footprint & goalset:
                    target = (nr,nc)
                    q.clear()
                    break
                q.append((nr,nc))
    if target is None:
        return None
    path = []
    cur = target
    while cur in parent:
        cur, name = parent[cur]
        path.append(name)
    path.reverse()
    return path

f = gridenv.reset()
total_actions = 0
BUDGET = 900
log = []

def run_path(path):
    global f, total_actions
    for act in path:
        f = gridenv.step(act)
        total_actions += 1
        log.append((act, f.state, f.levels_completed))
        if f.state != "NOT_FINISHED":
            return False
        if total_actions >= BUDGET:
            return False
    return True

while f.state == "NOT_FINISHED" and total_actions < BUDGET:
    grid = f.grids[-1]
    sp = special(grid)
    if 12 not in sp:
        print("no block found, stopping")
        break
    bb = bbox(sp[12])
    r0,r1,c0,c1 = bb
    H = r1-r0+1; W = c1-c0+1

    collectible = list(sp.get(0, [])) + list(sp.get(1, []))
    collectible = [p for p in collectible if p[0] <= 50]
    if collectible:
        colset = set(collectible)
        path = bfs_path(grid, (r0,c0), H, W, colset)
        if path:
            print("level", f.levels_completed, "collect path", path)
            if not run_path(path):
                if f.state != "NOT_FINISHED":
                    break
                print("collect path exhausted budget")
                break
            grid = f.grids[-1]
            sp = special(grid)
            bb = bbox(sp[12])
            r0,r1,c0,c1 = bb

    goal_comp = find_goal(sp, bb)
    if goal_comp is None:
        print("no goal found, stopping")
        break
    goalset = set(goal_comp)
    path = bfs_path(grid, (r0,c0), H, W, goalset)
    if not path:
        print("no path found for level", f.levels_completed)
        break
    print("level", f.levels_completed, "goal path", path, "goal", bbox(goal_comp), "start", (r0,c0))
    if not run_path(path):
        if f.state != "NOT_FINISHED":
            break
    print("after path: state", f.state, "levels_completed", f.levels_completed, "total_actions", total_actions)

print("FINAL", f.state, f.levels_completed, f.win_levels, total_actions)
