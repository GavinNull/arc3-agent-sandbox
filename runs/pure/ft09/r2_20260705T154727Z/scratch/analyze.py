import gridenv
def runs(row):
    res=[]
    cur=None
    for c,v in enumerate(row):
        if cur is None or v!=cur[2]:
            if cur: res.append(tuple(cur))
            cur=[c,c,v]
        else:
            cur[1]=c
    if cur: res.append(tuple(cur))
    return res

def analyze(g):
    # find rows that aren't uniform (background 4) -- print run-length encoding for interesting rows
    for r in range(64):
        rr = runs(g[r])
        if len(rr) > 1:
            interesting = [x for x in rr if x[2] not in (4,)]
            if interesting:
                print(r, rr)

if __name__ == "__main__":
    f = gridenv.reset()
    clicks=[(36,36),(36,44),(52,44),(36,52)]
    for x,y in clicks:
        f=gridenv.step('ACTION6',x=x,y=y)
    g = f.grids[-1]
    analyze(g)
