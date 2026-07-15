import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv
from lib import bbox_show, show

def diff(a,b):
    pts=[]
    for r in range(64):
        for c in range(64):
            if a[r][c]!=b[r][c]:
                pts.append((r,c,a[r][c],b[r][c]))
    return pts

f = gridenv.reset()
prev = f.grids[-1]

candidates = [(6,6),(6,20),(20,6),(46,6),(50,6),(6,46),(6,50),(46,46),(20,20),
              (12,12),(16,16),(12,46),(46,12),(46,46),
              (38,38),(38,50),(50,38),(20,44),(44,20),(6,38),(38,6)]
for (x,y) in candidates:
    f = gridenv.step("ACTION6", x=x, y=y)
    cur = f.grids[-1]
    d = diff(prev, cur)
    print(f"click(x={x},y={y}) -> diffs={len(d)} state={f.state} nframes={len(f.grids)}")
    if d:
        print(d[:20])
    prev = cur
