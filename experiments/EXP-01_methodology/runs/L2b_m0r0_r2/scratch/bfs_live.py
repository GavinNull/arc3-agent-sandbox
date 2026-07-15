import sys, json
from pathlib import Path
from collections import deque
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wrapper

MOVES = ["ACTION1","ACTION2","ACTION3","ACTION4"]

def blockpos(g):
    cells=[(r,c) for r in range(64) for c in range(64) if g[r][c]==10]
    left=[c for c in cells if c[1]<32]
    right=[c for c in cells if c[1]>=32]
    lr=min(x[0] for x in left); lc=min(x[1] for x in left)
    rr=min(x[0] for x in right); rc=min(x[1] for x in right)
    return (lr,lc,rr,rc)

def replay(seq):
    f = wrapper.do_reset()
    for a in seq:
        f = wrapper.act(a)
    return f

start_f = wrapper.do_reset()
start_pos = blockpos(start_f.grids[-1])
print("start", start_pos, file=sys.stderr)

visited = {start_pos: []}
frontier = deque([start_pos])
win_seq = None

while frontier and win_seq is None:
    cur = frontier.popleft()
    seq = visited[cur]
    for a in MOVES:
        f = replay(seq + [a])
        pos = blockpos(f.grids[-1])
        if f.levels_completed > 0 or f.state == "WIN":
            print("WIN FOUND", seq+[a], file=sys.stderr)
            win_seq = seq + [a]
            break
        if pos == cur:
            continue  # blocked, no move
        if pos not in visited:
            visited[pos] = seq + [a]
            frontier.append(pos)
    if win_seq:
        break

print("total states", len(visited), file=sys.stderr)
json.dump({"visited": {str(k): v for k,v in visited.items()}, "win_seq": win_seq}, open("scratch/bfs_result.json","w"))
print("done", file=sys.stderr)
