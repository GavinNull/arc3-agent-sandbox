"""Level 5: edit legend (12 panels) so that a-word -> 7-word -> b-word holds.

Groups i=0..2, panels per group: K(a,1) W(7,2 lockstep) P(7,1) Q(b,1).
Choose bijection f: position j -> group g (K_g = T_j), offsets d_g for W,
and (P,Q) letters so translation yields B. Minimize presses + moves.
"""
import json, itertools
from pathlib import Path
from send import send
from solver2 import to_grid, panel_glyphs, runs, last_full, load_cycles, find_cycle

def parse5(grid):
    panels = []
    r = 1
    while r < 41:
        row_has = [c for c in range(64) if grid[r][c] not in (2, 0)]
        prev_empty = all(grid[r-1][c] in (2, 0) for c in range(64))
        if row_has and prev_empty and any(grid[r][c] not in (2, 3, 0) for c in range(64)):
            rs = [x for x in runs(grid, r, 2) if grid[r][x[0]] != 0]
            for c0, w in rs:
                panels.append({"r": r, "c": c0, "w": w, "color": grid[r][c0],
                               "glyphs": panel_glyphs(grid, r, c0, w)})
            r += 7
        else:
            r += 1
    brows = []
    r = 42
    while r < 62:
        if any(grid[r][c] != 3 for c in range(64)) and all(grid[r-1][c] == 3 for c in range(64)):
            rs = [x for x in runs(grid, r, 3) if grid[r][x[0]] != 0]
            if rs:
                c0, w = rs[0]
                brows.append({"color": grid[r][c0], "glyphs": panel_glyphs(grid, r, c0, w)})
                r += 7
                continue
        r += 1
    top, bot = brows
    sel = None
    for i, p in enumerate(panels):
        if grid[p["r"] - 3][p["c"] + 1] == 0 and grid[p["r"] + 9][p["c"] + 1] == 0:
            sel = i
    return panels, top, bot, sel

def cyc_idx(cyc):
    return {g: i for i, g in enumerate(cyc)}

def cdist(a, b, idx, L=7):
    d = (idx[b] - idx[a]) % L
    return min(d, L - d)

def solve_plan(panels, top, bot, sel):
    T, B = top["glyphs"], bot["glyphs"]
    groups = [panels[4*i:4*i+4] for i in range(3)]
    for g in groups:
        assert [p["w"] for p in g] == [7, 14, 7, 7], g
    ca = find_cycle([g[0]["glyphs"][0] for g in groups] + list(T))
    c7 = find_cycle([x for g in groups for x in g[1]["glyphs"] + g[2]["glyphs"]])
    cb = find_cycle([g[3]["glyphs"][0] for g in groups] + list(B))
    assert ca and c7 and cb, ("missing cycle", bool(ca), bool(c7), bool(cb))
    ia, i7, ib = cyc_idx(ca), cyc_idx(c7), cyc_idx(cb)
    best = None
    for f in itertools.permutations(range(3)):  # f[j] = group for position j
        # key presses
        kcost = sum(cdist(groups[f[j]][0]["glyphs"][0], T[j], ia) for j in range(3))
        for ds in itertools.product(range(7), repeat=3):  # offset per group's W
            S = []
            wcost = 0
            for j in range(3):
                g = f[j]
                w = groups[g][1]["glyphs"]
                d = ds[g]
                S += [c7[(i7[w[0]] + d) % 7], c7[(i7[w[1]] + d) % 7]]
                # cost counted per group once (below)
            for g in range(3):
                wcost += min(ds[g], 7 - ds[g])
            # required map S[m] -> B[m]
            req = {}
            ok = True
            for m in range(6):
                if req.setdefault(S[m], B[m]) != B[m]:
                    ok = False; break
            if not ok or len(req) > 3:
                continue
            # assign req entries to 3 (P,Q) slots
            items = list(req.items())
            for assign in itertools.permutations(range(3), len(items)):
                pq = {}
                mcost = 0
                for (sL, bL), slot in zip(items, assign):
                    P, Q = groups[slot][2], groups[slot][3]
                    mcost += cdist(P["glyphs"][0], sL, i7) + cdist(Q["glyphs"][0], bL, ib)
                    pq[slot] = (sL, bL)
                # extras: keep current unless P conflicts with req keys
                extra_cost = 0
                used_p = {v[0] for v in pq.values()}
                bad = False
                for slot in range(3):
                    if slot in pq:
                        continue
                    Pcur = groups[slot][2]["glyphs"][0]
                    Qcur = groups[slot][3]["glyphs"][0]
                    if Pcur in req and req[Pcur] != Qcur:
                        # move P to a letter not in req and not colliding
                        cands = [(cdist(Pcur, L7, i7), L7) for L7 in c7
                                 if L7 not in req and L7 not in used_p]
                        if not cands:
                            bad = True; break
                        cst, L7 = min(cands)
                        extra_cost += cst
                        pq[slot] = (L7, Qcur)
                    else:
                        used_p.add(Pcur)
                        pq[slot] = (Pcur, Qcur)
                if bad:
                    continue
                # duplicate P letters overall with different Q?
                pl = list(pq.values())
                seenp = {}
                if any(seenp.setdefault(p, q) != q for p, q in pl):
                    continue
                total = kcost + wcost + mcost + extra_cost
                if best is None or total < best[0]:
                    best = (total, f, ds, dict(pq))
    total, f, ds, pq = best
    # build desired glyphs per panel index
    desired = {}
    for j in range(3):
        desired[4*f[j] + 0] = (T[j],)
    for g in range(3):
        w = groups[g][1]["glyphs"]
        d = ds[g]
        desired[4*g + 1] = tuple(c7[(i7[x] + d) % 7] for x in w)
        desired[4*g + 2] = (pq[g][0],)
        desired[4*g + 3] = (pq[g][1],)
    cycles = {}
    for i in range(12):
        cycles[i] = [ca, c7, c7, cb][i % 4]
    return desired, cycles, total

def route(sel, need, N=12):
    # DP over subsets for ring visiting
    import functools
    need = tuple(sorted(need))
    pos_of = {p: i for i, p in enumerate(need)}
    n = len(need)
    def rd(a, b):
        d = (b - a) % N
        return min(d, N - d)
    best = {}
    import heapq
    start = (frozenset(), sel)
    dist = {start: 0}
    pq = [(0, 0, frozenset(), sel, [])]
    cnt = 0
    while pq:
        c, _, visited, pos, path = heapq.heappop(pq)
        if len(visited) == n:
            return path
        for p in need:
            if p in visited:
                continue
            nv = visited | {p}
            nc = c + rd(pos, p)
            key = (nv, p)
            if key not in dist or dist[key] > nc:
                dist[key] = nc
                cnt += 1
                heapq.heappush(pq, (nc, cnt, nv, p, path + [p]))
    return []

def main():
    res = last_full()
    grid = to_grid(res)
    panels, top, bot, sel = parse5(grid)
    desired, cycles, total = solve_plan(panels, top, bot, sel)
    need = [i for i in range(12) if tuple(panels[i]["glyphs"]) != desired[i]]
    print("presses:", total, "panels to edit:", need)
    order = route(sel, need)
    N = 12
    pos = sel
    for tgt in order:
        p = panels[tgt]
        cyc = cycles[tgt]
        idx = cyc_idx(cyc)
        d = (tgt - pos) % N
        acts = [["step", "ACTION4"]] * d if d <= N - d else [["step", "ACTION3"]] * (N - d)
        d2 = (idx[desired[tgt][0]] - idx[p["glyphs"][0]]) % 7
        acts += [["step", "ACTION1"]] * d2 if d2 <= 7 - d2 else [["step", "ACTION2"]] * (7 - d2)
        acts[-1] = acts[-1] + ["full"]
        r = send(acts, timeout=300)[-1]
        if "error" in r:
            print(json.dumps(r)); raise SystemExit(1)
        print(tgt, {k: r[k] for k in ("state", "levels", "count")})
        grid = to_grid(r)
        panels, top, bot, sel = parse5(grid)
        pos = sel
        if sel != tgt:
            print("WARN: cursor at", sel, "expected", tgt)
        if r["state"] != "NOT_FINISHED":
            print("FINISHED:", r["state"])
            return
        got = tuple(panels[tgt]["glyphs"])
        if got != desired[tgt]:
            print("WARN: panel", tgt, "not as desired")
    print("done; state", r["state"], "levels", r["levels"])

if __name__ == "__main__":
    main()
