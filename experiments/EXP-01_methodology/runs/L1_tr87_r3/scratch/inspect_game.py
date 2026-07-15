from arc_agi import Arcade,OperationMode
from pathlib import Path

root=Path(__file__).resolve().parents[1]/'environment_files'
env=Arcade(OperationMode.OFFLINE,str(root)).make('game_B')
g=env.game
for li in range(6):
    if li:
        g._current_level_index=li; g.on_set_level(g.current_level)
    nm=lambda xs:[s.name for s in xs]
    print('LEVEL',li+1,'data',g.current_level.data)
    print('SRC',nm(g.zvojhrjxxm)); print('DST',nm(g.ztgmtnnufb))
    for i,(a,b) in enumerate(g.cifzvbcuwqe): print('R',i,nm(a),'->',nm(b))
