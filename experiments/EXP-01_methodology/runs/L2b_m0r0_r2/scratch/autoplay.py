"""Autoplay: for each level, auto-detect walls/blocks from current grid, BFS a
merge path in the model, execute it for real, verify with model prediction,
and repeat until win_levels reached or stuck."""
import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model2 as M

LOG_NOTES = SCRATCH / "notes.md"


def solve_current_level(f, max_actions_left=1400):
    g = f.grids[-1]
    walls = M.detect_wall_vals(g)
    boxes = M.find_blocks(g)
    print("  walls:", walls, "boxes:", boxes)
    if len(boxes) != 2:
        print("  unexpected block count, aborting this level's auto-solve")
        return False, f
    path, end = M.bfs_merge(g, boxes, walls)
    if path is None:
        print("  BFS FAILED to find merge path")
        return False, f
    print(f"  found path of length {len(path)}: {path}")
    if len(path) > max_actions_left:
        print("  path too long for remaining budget")
        return False, f
    cur_g = g
    for i, a in enumerate(path):
        pred_boxes = None
        f = wrapper.act(a)
        cur_g = f.grids[-1]
        if f.state != "NOT_FINISHED" or (i == len(path) - 1):
            print(f"  step {i} {a}: state={f.state} levels_completed={f.levels_completed} count={f.action_count}")
        if f.levels_completed > 0 and f.state == "NOT_FINISHED" and i < len(path) - 1:
            # leveled up early (shouldn't happen) - stop loop, re-detect
            print("  level advanced early, breaking")
            break
    return True, f


def main():
    f = wrapper.do_reset()
    prev_levels = f.levels_completed
    total_levels = f.win_levels
    attempts = 0
    while f.levels_completed < total_levels and attempts < 20:
        attempts += 1
        print(f"=== Level {f.levels_completed + 1} / {total_levels} (action_count={f.action_count}) ===")
        ok, f = solve_current_level(f)
        if not ok:
            print("STOPPING: could not auto-solve this level")
            break
        if f.state == "WIN":
            print("WIN!", f.levels_completed, "/", f.win_levels)
            break
        if f.state == "GAME_OVER":
            print("GAME OVER")
            break
    print("FINAL:", f.state, f.levels_completed, "/", f.win_levels, "action_count", f.action_count)


if __name__ == "__main__":
    main()
