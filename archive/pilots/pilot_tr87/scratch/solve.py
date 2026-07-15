import json,sys
from pathlib import Path
from parse import load,block,show,pairs,word
g=load(sys.argv[1])
ps=pairs(g)
slots=[15,22,29,36,43]
mid=word(g,41,slots)
bot=word(g,52,slots)
alphaA=[a for a,b in ps]; alphaB=[b for a,b in ps]
def idx(al,x):
    for i,y in enumerate(al):
        if x==y: return i
    return None
print('middle indices (A-alphabet):',[idx(alphaA,x) for x in mid])
print('middle indices (B-alphabet):',[idx(alphaB,x) for x in mid])
print('bottom indices  (B-alphabet):',[idx(alphaB,x) for x in bot])
print('bottom indices  (A-alphabet):',[idx(alphaA,x) for x in bot])
for i,x in enumerate(mid):
    if idx(alphaA,x) is None and idx(alphaB,x) is None:
        print('unknown middle glyph',i); print(show(x))
