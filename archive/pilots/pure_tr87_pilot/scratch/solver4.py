"""Level-4 type: banners fixed, legend editable. Fill legend by in-order tiling."""
import json
from pathlib import Path
from send import send
from solver2 import (to_grid, canon, bitmap, panel_glyphs, runs, last_full,
                     load_cycles, save_cycle, find_cycle)

def parse4(grid):
    # legend panels in reading order with (r0, c0, w, color, glyphs)
    panels = []
    r = 1
    while r < 40:
        if any(grid[r][c] not in (2, 0) for c in range(64)) and all(grid[r-1][c] in (2, 0) for c in range(64)):
            if all(grid[r][c] in (2, 3, 0) for c in range(64)):
                break
            rs = [x for x in runs(grid, r, 2) if grid[r][x[0]] != 0]
            for c0, w in rs:
                panels.append({"r": r, "c": c0, "w": w, "color": grid[r][c0],
                               "glyphs": panel_glyphs(grid, r, c0, w)})
            r += 7
        else:
            r += 1
    # banners (below, bg 3): two bordered panels ~rows 43 and 52
    brows = []
    r = 40
    while r < 62:
        if any(grid[r][c] != 3 for c in range(64)) and all(grid[r-1][c] == 3 for c in range(64)):
            rs = [x for x in runs(grid, r, 3) if grid[r][x[0]] != 0]
            if rs:
                c0, w = rs[0]
                brows.append({"r": r, "c": c0, "w": w, "color": grid[r][c0],
                              "glyphs": panel_glyphs(grid, r, c0, w)})
                r += 7
                continue
        r += 1
    assert len(brows) == 2, brows
    top_word, bot_word = brows[0], brows[1]
    # selector: find 0-box; its inner cols c+? match panel inner region (c0+1..c0+w-2)
    sel = None
    for i, p in enumerate(panels):
        rr, cc = p["r"] - 3, p["c"] + 1
        if grid[rr][cc] == 0:
            sel = i
    return panels, top_word, bot_word, sel

def desired_assignment(panels, top_word, bot_word):
    """In-order tiling: keys (panels with top color) tile top word; values tile bottom."""
    des = [None] * len(panels)
    ti = bi = 0
    for i, p in enumerate(panels):
        k = p["w"] // 7
        if p["color"] == top_word["color"]:
            des[i] = tuple(top_word["glyphs"][ti:ti+k]); ti += k
        elif p["color"] == bot_word["color"]:
            des[i] = tuple(bot_word["glyphs"][bi:bi+k]); bi += k
        else:
            raise RuntimeError("panel color matches no banner")
    assert ti == len(top_word["glyphs"]) and bi == len(bot_word["glyphs"]), (ti, bi)
    return des

def solve4():
    res = last_full()
    grid = to_grid(res)
    while True:
        panels, tw, bw, sel = parse4(grid)
        des = desired_assignment(panels, tw, bw)
        need = [i for i, p in enumerate(panels) if tuple(p["glyphs"]) != des[i]]
        print("need:", need, "sel:", sel)
        if not need:
            print("all set but not finished?")
            return res
        N = len(panels)
        # nearest needed panel
        def dist(a, b):
            d = (b - a) % N
            return min(d, N - d), d
        need.sort(key=lambda i: dist(sel, i)[0])
        tgt = need[0]
        mvmin, d = dist(sel, tgt)
        acts = []
        acts += [["step", "ACTION4"]] * d if d <= N - d else [["step", "ACTION3"]] * (N - d)
        p = panels[tgt]
        cyc = find_cycle(list(p["glyphs"]) + list(des[tgt]))
        if cyc is None:
            # learn by pressing on this panel
            if acts:
                acts[-1] = acts[-1] + ["full"]
                r = send(acts)[-1]
                grid = to_grid(r)
                panels, tw, bw, sel = parse4(grid)
                p = panels[tgt]
            print("learning cycle on panel", tgt)
            cyc = [p["glyphs"][0]]
            while True:
                r = send([["step", "ACTION1", "full"]])[0]
                grid = to_grid(r)
                panels, tw, bw, sel = parse4(grid)
                bm = panels[tgt]["glyphs"][0]
                if bm == cyc[0]:
                    break
                cyc.append(bm)
                if len(cyc) > 12:
                    raise RuntimeError("no cycle")
            save_cycle(cyc)
            continue
        idx = {g: i for i, g in enumerate(cyc)}
        L = len(cyc)
        offs = {(idx[des[tgt][j]] - idx[p["glyphs"][j]]) % L for j in range(len(des[tgt]))}
        assert len(offs) == 1, f"non-uniform offset {offs}"
        d2 = offs.pop()
        acts += [["step", "ACTION1"]] * d2 if d2 <= L - d2 else [["step", "ACTION2"]] * (L - d2)
        acts[-1] = acts[-1] + ["full"]
        r = send(acts, timeout=300)[-1]
        if "error" in r:
            print(json.dumps(r)); raise SystemExit(1)
        print({k: r[k] for k in ("state", "levels", "count")})
        if r["state"] != "NOT_FINISHED" or r["levels"] != res["levels"]:
            return r
        grid = to_grid(r)
        res = r

if __name__ == "__main__":
    r = solve4()
    print("RESULT:", r["state"], "levels", r["levels"])
