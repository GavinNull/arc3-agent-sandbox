import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model
from view import value_counts, render

path = ['ACTION1', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
        'ACTION1', 'ACTION1', 'ACTION4', 'ACTION4', 'ACTION4', 'ACTION1', 'ACTION4']

f = wrapper.do_reset()
g = f.grids[-1]
for i, a in enumerate(path):
    pred = model.predict_move(g, a)
    f = wrapper.act(a)
    g2 = f.grids[-1]
    ok = all(pred[r][c] == g2[r][c] for r in range(1, 63) for c in range(64))
    print(i, a, "match" if ok else "MISMATCH", "state:", f.state, "levels_completed:", f.levels_completed, "count:", f.action_count)
    g = g2
    if f.state != "NOT_FINISHED":
        print("GAME ENDED:", f.state)
        break

f2 = wrapper.act("ACTION5")
g2 = f2.grids[-1]
print("post-check state", f2.state, "levels_completed", f2.levels_completed,
      "win_levels", f2.win_levels, "action_count", f2.action_count, "avail", f2.available_actions)
print(value_counts(g2))
print(render(g2))
