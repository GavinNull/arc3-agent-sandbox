import gridenv, collections

def find_color_block(g, color):
    pts = [(x,y) for y,row in enumerate(g) for x,c in enumerate(row) if c==color]
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys=[p[1] for p in pts]
    return (min(xs), min(ys))

def solve_level(f):
    g = f.grids[-1]
    # find player block color 9 (with a 4 marker) and goal block color 14
    start_tl = find_color_block(g, 9)
    goal_tl = find_color_block(g, 14)
    if start_tl is None or goal_tl is None:
        return None
    bx, by = start_tl
    gx, gy = goal_tl
    step = 6
    ox, oy = bx % step, by % step
    ncols = (64 - ox) // step
    nrows = (64 - oy) // step
    xs = [ox + step*i for i in range(ncols)]
    ys = [oy + step*j for j in range(nrows)]
    def free(col,row):
        if row<0 or row>=64 or col<0 or col>=64:
            return False
        v = g[row][col]
        return v!=5 and v!=8
    def node_safe(i,j):
        x = xs[i]; y = ys[j]
        for dy in range(3):
            for dx in range(3):
                v = g[y+dy][x+dx] if y+dy<64 and x+dx<64 else 5
                if v == 8:
                    return False
        return True
    adj = collections.defaultdict(list)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            if not node_safe(i,j):
                continue
            if i<len(xs)-1 and node_safe(i+1,j) and free(x+4,y+1):
                adj[(i,j)].append((i+1,j)); adj[(i+1,j)].append((i,j))
            if j<len(ys)-1 and node_safe(i,j+1) and free(x+1,y+4):
                adj[(i,j)].append((i,j+1)); adj[(i,j+1)].append((i,j))
    start = ((bx-ox)//step, (by-oy)//step)
    goal = ((gx-ox)//step, (gy-oy)//step)
    q=collections.deque([start]); prev={start:None}
    while q:
        node=q.popleft()
        if node==goal: break
        for m in adj[node]:
            if m not in prev:
                prev[m]=node; q.append(m)
    if goal not in prev:
        return None
    path=[goal]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    path.reverse()
    def action_for(a,b):
        dx=b[0]-a[0]; dy=b[1]-a[1]
        if dx==1: return 'ACTION4'
        if dx==-1: return 'ACTION3'
        if dy==1: return 'ACTION2'
        if dy==-1: return 'ACTION1'
    return [action_for(path[i],path[i+1]) for i in range(len(path)-1)]

if __name__ == '__main__':
    f = gridenv.reset()
    print('reset', f.state, f.levels_completed, f.win_levels, f.action_count)

    max_iters = 30
    for it in range(max_iters):
        if f.state == 'WIN':
            print('WIN reached overall')
            break
        prev_completed = f.levels_completed
        acts = solve_level(f)
        if acts is None:
            print('could not solve level', it, 'state', f.state)
            break
        for a in acts:
            f = gridenv.step(a)
            if f.state in ('WIN','GAME_OVER'):
                break
        print('iter', it, 'state', f.state, 'levels_completed', f.levels_completed, 'win_levels', f.win_levels, 'action_count', f.action_count)
        if f.state == 'GAME_OVER':
            break
        if f.levels_completed == prev_completed and f.state=='NOT_FINISHED':
            print('level not completed, stopping to avoid loop')
            break

    print('FINAL', f.state, f.levels_completed, f.win_levels, f.action_count)
