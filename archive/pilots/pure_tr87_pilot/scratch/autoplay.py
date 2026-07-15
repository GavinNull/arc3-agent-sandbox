"""Loop: parse last full frame from res.json, plan, execute, until WIN."""
import json, itertools
from pathlib import Path
from send import send
from solver import to_grid, parse, canon, bitmap, COLS, load_cycle, save_cycle, cur_slot

SCR = Path(__file__).resolve().parent

def last_full():
    r = json.loads((SCR / "res.json").read_text())
    for res in reversed(r["results"]):
        if isinstance(res, dict) and "full" in res:
            return res
    return None

def plan_and_run(res):
    grid = to_grid(res)
    pairs, target, current, sel = parse(grid)
    a2s = dict(pairs)
    s_set = set(p[1] for p in pairs)
    cyc = load_cycle()
    cyc_index = {g: i for i, g in enumerate(cyc)}
    known = all(c in cyc_index for c in current)
    extra_s = [g for g in cyc if g not in s_set]
    desired = []
    ok = True
    for t in target:
        if t in a2s:
            desired.append(a2s[t])
        elif len(extra_s) == 1:
            desired.append(extra_s[0])
        else:
            ok = False
    if not (known and ok and all(d in cyc_index for d in desired)):
        # relearn cycle at current selector slot
        print("relearning cycle...")
        cyc = [cur_slot(grid, sel)]
        while True:
            r = send([["step", "ACTION1", "full"]])[0]
            grid = to_grid(r)
            bm = cur_slot(grid, sel)
            if bm == cyc[0]:
                break
            cyc.append(bm)
            if len(cyc) > 12:
                raise RuntimeError("no cycle found")
        save_cycle(cyc)
        return plan_and_run(r)
    L = len(cyc)
    need = [i for i in range(5) if current[i] != desired[i]]
    if not need:
        print("nothing to change; pressing A1x7 no-op cycle? unexpected")
        return res
    def move_cost(a, b):
        d = (b - a) % 5
        return min(d, 5 - d)
    best = None
    for perm in itertools.permutations(need):
        pos, mv = sel, 0
        for s in perm:
            mv += move_cost(pos, s); pos = s
        if best is None or mv < best[0]:
            best = (mv, perm)
    mv, perm = best
    acts = []
    pos = sel
    for s in perm:
        d = (s - pos) % 5
        acts += [["step", "ACTION4"]] * d if d <= 2 else [["step", "ACTION3"]] * (5 - d)
        pos = s
        d2 = (cyc_index[desired[s]] - cyc_index[current[s]]) % L
        acts += [["step", "ACTION1"]] * d2 if d2 <= L - d2 else [["step", "ACTION2"]] * (L - d2)
    acts[-1] = acts[-1] + ["full"]
    print(f"level plan: {len(acts)} actions")
    results = send(acts, timeout=600)
    final = results[-1]
    if "error" in final:
        print(final); raise SystemExit(1)
    print({k: final[k] for k in ("state", "levels", "count")})
    return final

res = last_full()
while res["state"] == "NOT_FINISHED":
    res = plan_and_run(res)
print("DONE:", res["state"], "levels", res["levels"])
