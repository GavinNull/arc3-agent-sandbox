import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv
from explore import log_transition, grid_summary

if __name__ == "__main__":
    action = sys.argv[1]
    x = int(sys.argv[2]) if len(sys.argv) > 2 else None
    y = int(sys.argv[3]) if len(sys.argv) > 3 else None
    prev = gridenv._convert(gridenv._wrapper.observation_space) if gridenv._wrapper else None
    f = gridenv.step(action, x=x, y=y)
    print("action:", action, x, y)
    print("state:", f.state, "levels_completed:", f.levels_completed)
    print("available_actions:", f.available_actions)
    print("action_count:", f.action_count)
    print("grid value counts:", grid_summary(f.grids[-1]))
    log_transition(prev.state if prev else None, action, {"x": x, "y": y}, f)
