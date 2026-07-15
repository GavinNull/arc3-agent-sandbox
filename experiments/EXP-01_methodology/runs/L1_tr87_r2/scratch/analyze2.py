import json
from pathlib import Path

txt = Path("scratch/f_new.json").read_text()
if "\t" in txt.split("\n",1)[0]:
    txt = txt.split("\t",1)[1]
grid = json.loads(txt)

def sub(r0,c0,h,w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def norm(g, bordercolor):
    # convert to binary: 1 if ==5 (path) else 0
    return [[1 if v==5 else 0 for v in row] for row in g]

def rot90(g):
    return [list(row) for row in zip(*g[::-1])]

def flip(g):
    return [row[::-1] for row in g]

def eq(a,b):
    return a==b

examples = [(4,11),(13,20),(21,28)]
for name,(r0,r1) in zip(["ex1","ex2","ex3"], examples):
    for label,c10,c7 in [("A",12,22),("B",35,45)]:
        left = norm(sub(r0,c10,7,7),10)
        right = norm(sub(r0,c7,7,7),7)
        found=None
        g=left
        for ri in range(4):
            for fl in [False,True]:
                gg = flip(g) if fl else g
                if eq(gg,right):
                    found=(ri,fl)
                g = rot90(g) if False else g
            g = rot90(left) if ri==0 else g
        # brute force properly
        found=None
        base=left
        for ri in range(4):
            cand = base
            for _ in range(ri):
                cand = rot90(cand)
            for fl in [False,True]:
                c = flip(cand) if fl else cand
                if c==right:
                    found=(ri,fl)
        print(name,label,"transform(rot,flip)=",found)
