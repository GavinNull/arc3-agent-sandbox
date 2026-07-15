import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import model
from plan import bfs, path_to

g0 = model.load_state("f4c3128b01bd6269")
seen, grids = bfs(g0)
merged = [k for k in seen if len(k) == 1]
print("num merged states:", len(merged))
if merged:
    # shortest path (BFS order gives shortest already for first found overall,
    # but let's pick the min-length path among merged states)
    best = None
    for k in merged:
        p = path_to(seen, k)
        if best is None or len(p) < len(best[1]):
            best = (k, p)
    print("shortest merge state:", best[0], "path len", len(best[1]))
    print("path:", best[1])
