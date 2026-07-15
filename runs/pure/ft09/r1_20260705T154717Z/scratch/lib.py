import gridenv

HEX="0123456789abcdef"
def show(grid, label="", r0=0,r1=63,c0=0,c1=63):
    print("---", label)
    for r in range(r0,r1+1):
        print("".join(HEX[grid[r][c]] for c in range(c0,c1+1)))

def bbox_show(grid,label=""):
    rows=[r for r in range(64) if any(v!=0 for v in grid[r])]
    if not rows:
        print("empty");return
    r0,r1=min(rows),max(rows)
    cols=[c for c in range(64) if any(grid[r][c]!=0 for r in range(64))]
    c0,c1=min(cols),max(cols)
    show(grid,label,r0,r1,c0,c1)
