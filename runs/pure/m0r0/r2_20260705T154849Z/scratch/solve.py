import gridenv
from collections import deque, Counter

def find_components(cells):
    cellset = set(cells)
    seen = set()
    comps = []
    for cell in cells:
        if cell in seen:
            continue
        stack = [cell]
        seen.add(cell)
        comp = []
        while stack:
            r,c = stack.pop()
            comp.append((r,c))
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    nb = (r+dr,c+dc)
                    if nb in cellset and nb not in seen:
                        seen.add(nb)
                        stack.append(nb)
        comps.append(comp)
    return comps

def extract(g):
    cells10 = [(r,c) for r in range(64) for c in range(64) if g[r][c]==10]
    comps = find_components(cells10)
    if len(comps) != 2:
        return None, comps, None
    boxes = []
    for comp in comps:
        rs = [r for r,c in comp]; cs = [c for r,c in comp]
        boxes.append((min(rs),max(rs),min(cs),max(cs)))
    cellsize = boxes[0][1]-boxes[0][0]+1
    phase_r = boxes[0][0] % cellsize
    phase_c = boxes[0][2] % cellsize
    row_samples = list(range(phase_r + cellsize//2, 64, cellsize))
    col_samples = list(range(phase_c + cellsize//2, 64, cellsize))
    N = len(row_samples)
    M = len(col_samples)
    vals = [[g[r][c] for c in col_samples] for r in row_samples]
    objs = []
    for r in range(N):
        for c in range(M):
            if vals[r][c]==10:
                objs.append((r,c))
    neigh_vals = []
    for (r,c) in objs:
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc = r+dr,c+dc
            if 0<=nr<N and 0<=nc<M and vals[nr][nc]!=10:
                neigh_vals.append(vals[nr][nc])
    open_val = Counter(neigh_vals).most_common(1)[0][0]
    maze = [[0 if (v==open_val or v==10) else 1 for v in row] for row in vals]
    return maze, objs, (N,M)

def solve(maze, objs, dims):
    N, M = dims
    def open_(r,c):
        return 0<=r<N and 0<=c<M and maze[r][c]==0
    (rL,cL),(rR,cR) = objs[0], objs[1]
    if cL > cR:
        (rL,cL),(rR,cR) = (rR,cR),(rL,cL)
    start=(rL,cL,rR,cR)
    def step(st, drL,dcL,drR,dcR):
        rL,cL,rR,cR=st
        nrL,ncL = rL+drL, cL+dcL
        nrR,ncR = rR+drR, cR+dcR
        fL = (nrL,ncL) if open_(nrL,ncL) else (rL,cL)
        fR = (nrR,ncR) if open_(nrR,ncR) else (rR,cR)
        return (fL[0],fL[1],fR[0],fR[1])
    seen={start:None}
    q=deque([start])
    goal=None
    while q:
        st=q.popleft()
        rL,cL,rR,cR=st
        if cL==cR and rL==rR:
            goal=st
            break
        moves={
          'ACTION1': step(st,-1,0,-1,0),
          'ACTION2': step(st,1,0,1,0),
          'ACTION3': step(st,0,-1,0,1),
          'ACTION4': step(st,0,1,0,-1),
        }
        for name,ns in moves.items():
            if ns not in seen:
                seen[ns]=(st,name)
                q.append(ns)
    if goal is None:
        return None
    path=[]
    cur=goal
    while seen[cur] is not None:
        prev,name=seen[cur]
        path.append(name)
        cur=prev
    path.reverse()
    return path

f = gridenv.reset()
print('start', f.state, f.levels_completed, f.win_levels)
total_actions = 0
level_retry_count = {}
max_retries_per_level = 3
step_budget = 280

while total_actions < step_budget:
    if f.state == 'WIN':
        break
    if f.state == 'GAME_OVER':
        print('GAME_OVER, final. stopping.')
        break
    lvl = f.levels_completed
    level_retry_count[lvl] = level_retry_count.get(lvl,0)+1
    if level_retry_count[lvl] > max_retries_per_level:
        print('too many retries on level', lvl, 'stopping')
        break
    g = f.grids[-1]
    maze, objs, dims = extract(g)
    if len(objs) != 2:
        print('unexpected obj count', len(objs), 'stopping auto-solve')
        break
    path = solve(maze, objs, dims)
    if path is None:
        print('no solution found for this level layout, stopping')
        break
    print('level', lvl, 'attempt', level_retry_count[lvl], 'executing path len', len(path))
    start_lvl = f.levels_completed
    for act in path:
        f = gridenv.step(act)
        total_actions += 1
        if f.state != 'NOT_FINISHED' or total_actions >= step_budget:
            break
    print('after attempt:', f.state, f.levels_completed, f.win_levels, 'action_count', f.action_count, 'total_actions', total_actions)

print('FINAL', f.state, f.levels_completed, f.win_levels, 'total_actions_this_script', total_actions)
