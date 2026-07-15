import json
from pathlib import Path

txt = Path("scratch/f_new.json").read_text()
if "\t" in txt.split("\n",1)[0]:
    txt = txt.split("\t",1)[1]
data = json.loads(txt)
grid = data  # 64x64

def sub(r0,c0,h,w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def show(g):
    for row in g:
        print(" ".join(str(x) for x in row))
    print()

# example boxes: 10-box interiors and 7-box interiors, each 7x7 with border
# block1 rows 4-10, 10-box at col12-18, 7-box at col22-28; second pair at col35-41,45-51
blocks_rows = [(4,10),(13,19),(22,28)]  # wait need 7 rows: 4..10 inclusive =7
for name,(r0,r1) in zip(["ex1","ex2","ex3"], [(4,11),(13,20),(21,28)]):
    h=7
    left10 = sub(r0,12,7,7)
    right7 = sub(r0,22,7,7)
    left10b = sub(r0,35,7,7)
    right7b = sub(r0,45,7,7)
    print(f"=== {name} pairA (10@12, 7@22) ===")
    show(left10); show(right7)
    print(f"=== {name} pairB (10@35, 7@45) ===")
    show(left10b); show(right7b)
