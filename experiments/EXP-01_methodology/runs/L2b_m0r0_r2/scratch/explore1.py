import sys
sys.path.insert(0, ".")
import wrapper

f = wrapper.do_reset()
g = f.grids[-1]
print("state", f.state, "levels_completed", f.levels_completed, "win_levels", f.win_levels)
print("available_actions", f.available_actions, "action_count", f.action_count)
HEX = "0123456789abcdef"
for row in g:
    print("".join(HEX[c] if c != 0 else "." for c in row))
