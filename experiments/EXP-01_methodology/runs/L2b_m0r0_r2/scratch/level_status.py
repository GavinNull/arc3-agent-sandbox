import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model

f = wrapper._last_frame
if f is None:
    f = wrapper.do_reset()
g = f.grids[-1]
print("state", f.state, "levels_completed", f.levels_completed, "win_levels", f.win_levels,
      "action_count", f.action_count, "avail", f.available_actions)
print("blocks:", model.find_blocks(g))
from view import value_counts
print(value_counts(g))
