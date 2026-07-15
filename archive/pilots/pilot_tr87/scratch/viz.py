import json
from pathlib import Path
import sys
b=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'scratch/f0.txt').read_text())
def show(r0,r1,c0,c1):
    for r in range(r0,r1):
        print(''.join('#' if b[r][c]==5 else '.' for c in range(c0,c1)))
    print()
show(40,47,14,49)
show(51,58,14,49)
for R in (4,13,22):
    for r in range(R,R+7):
        line=''
        for C in (12,22,35,45):
            line+=''.join('#' if b[r][c]==5 else '.' for c in range(C,C+7))+'  '
        print(line)
    print()
