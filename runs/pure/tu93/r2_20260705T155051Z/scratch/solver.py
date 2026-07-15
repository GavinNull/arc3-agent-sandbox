import gridenv
from collections import deque

def find_color_blocks(g, color):
    pts = [(x, y) for y in range(64) for x in range(64) if g[y][x] == color]
    return pts

def find_player(g):
    # player marker uses color 9 (with a 4 accent pixel)
    pts = find_color_blocks(g, 9)
    if not pts:
        pts = find_color_blocks(g, 4)
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys))

def find_target(g):
    pts = find_color_blocks(g, 14)
    if not pts:
        pts = find_color_blocks(g, 15)
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys))

def solve(g, spacing=6):
    px, py = find_player(g)
    tx, ty = find_target(g)
    ox, oy = px % spacing, py % spacing

    def nodeval(x, y):
        if 0 <= x < 64 and 0 <= y < 64:
            return g[y][x]
        return 5

    start = (px, py)
    goal = (tx, ty)

    dist = {start: 0}
    prev = {}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy, act in [(spacing,0,'ACTION4'), (-spacing,0,'ACTION3'), (0,spacing,'ACTION2'), (0,-spacing,'ACTION1')]:
            nx, ny = x+dx, y+dy
            mx, my = x + dx//2, y + dy//2
            if nodeval(mx,my) == 2 and nodeval(nx,ny) in (0,9,14) and (nx,ny) not in dist:
                dist[(nx,ny)] = dist[(x,y)] + 1
                prev[(nx,ny)] = ((x,y), act)
                q.append((nx,ny))

    if goal not in dist:
        return None
    path = []
    cur = goal
    while cur != start:
        p, act = prev[cur]
        path.append(act)
        cur = p
    path.reverse()
    return path

if __name__ == "__main__":
    f = gridenv.reset()
    total_actions = []
    level = 0
    while f.state == "NOT_FINISHED":
        g = f.grids[-1]
        path = solve(g)
        if path is None:
            print("no path found, stopping")
            break
        for a in path:
            f = gridenv.step(a)
        level += 1
        print("after level", level, "state", f.state, "levels_completed", f.levels_completed, "count", f.action_count)
        if f.state != "NOT_FINISHED":
            break
    print("FINAL", f.state, f.levels_completed, f.win_levels, f.action_count)
