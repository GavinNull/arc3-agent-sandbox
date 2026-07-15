"""General solver for game_B: translation puzzle with variable-width legend words.

Layout (bg: rows<34 color 2, rows>=34 color 3, row 63 budget):
- Legend rows 4-28 in 3 groups (r0=4,13,22): alternating panels left-icon(width 7,
  alphabet A = target's) and right-panel (width 7k, alphabet B = editable's).
- Target banner: border row 40, glyphs rows 41-45.
- Edit banner: border row 51, glyphs rows 52-56; selector box row 48/49 (color 0).
- ACTION1/2: cycle glyph at selector (+1/-1 in 7-cycle); ACTION3/4: selector -1/+1 (wrap).
Goal: edit word == concatenation of legend translations of target letters.
"""
import json, itertools
from pathlib import Path
from send import send

SCR = Path(__file__).resolve().parent

def to_grid(res):
    return [[int(ch, 16) for ch in line] for line in res["full"]]

def bitmap(grid, r0, c0):
    return tuple(tuple(1 if grid[r][c] == 5 else 0 for c in range(c0, c0+5)) for r in range(r0, r0+5))

def transforms(bm):
    def rot(b): return tuple(tuple(b[4-c][r] for c in range(5)) for r in range(5))
    def mir(b): return tuple(tuple(row[::-1]) for row in b)
    out = []
    b = bm
    for _ in range(4):
        out.append(b); out.append(mir(b))
        b = rot(b)
    return out

def canon(bm):
    return min(transforms(bm))

def runs(grid, row, bg):
    """(start, length) runs of non-bg cells on a row."""
    out, c = [], 0
    while c < 64:
        if grid[row][c] != bg:
            s = c
            while c < 64 and grid[row][c] != bg:
                c += 1
            out.append((s, c - s))
        else:
            c += 1
    return out

def panel_glyphs(grid, border_row, c0, width):
    k = width // 7
    return [canon(bitmap(grid, border_row + 1, c0 + 1 + 7*j)) for j in range(k)]

def parse(grid):
    # legend row groups: scan top area (bg 2); border row = nonempty runs preceded by empty row
    pairs = []  # (key_color, key_word, val_color, val_word)
    r = 1
    while r < 40:
        if any(grid[r][c] != 2 for c in range(64)) and all(grid[r-1][c] == 2 for c in range(64)):
            if all(grid[r][c] in (2, 3) for c in range(64)):
                break  # reached lower bg area
            rs = runs(grid, r, 2)
            assert len(rs) % 2 == 0, (r, rs)
            for i in range(0, len(rs), 2):
                (ca, wa), (cb, wb) = rs[i], rs[i+1]
                pairs.append((grid[r][ca], tuple(panel_glyphs(grid, r, ca, wa)),
                              grid[r][cb], tuple(panel_glyphs(grid, r, cb, wb))))
            r += 7
        else:
            r += 1
    (tc, tw), = runs(grid, 40, 3)
    tcol = grid[40][tc]
    target = panel_glyphs(grid, 40, tc, tw)
    (ec, ew), = runs(grid, 51, 3)
    ecol = grid[51][ec]
    slots = [ec + 1 + 7*j for j in range(ew // 7)]
    current = [canon(bitmap(grid, 52, c)) for c in slots]
    sel = None
    for s, w in runs(grid, 48, 3):
        if grid[48][s] == 0:
            sel = slots.index(s)
    return (pairs, tcol, ecol), target, current, slots, sel

CYCLE_FILE = SCR / "cycles.json"

def _ckey(cyc_or_glyphs):
    return json.dumps(sorted([[list(r) for r in g] for g in cyc_or_glyphs]))

def load_cycles():
    if CYCLE_FILE.exists():
        return json.loads(CYCLE_FILE.read_text())
    return {}

def find_cycle(glyphs):
    """glyphs: iterable of canon bitmaps; find cached cycle containing all."""
    for cyc_json in load_cycles().values():
        cyc = [tuple(tuple(r) for r in g) for g in cyc_json]
        if all(g in cyc for g in glyphs):
            return cyc
    return None

def save_cycle(cyc):
    d = load_cycles()
    d[_ckey(cyc)] = [[list(r) for r in g] for g in cyc]
    CYCLE_FILE.write_text(json.dumps(d))

def tokenize(seq, legend):
    sols = set()
    def rec(i, out):
        if i == len(seq):
            sols.add(tuple(out)); return
        for k, v in legend.items():
            if tuple(seq[i:i+len(k)]) == k:
                rec(i + len(k), out + list(v))
    rec(0, [])
    return sols

def translate(leginfo, target, N):
    pairs, tcol, ecol = leginfo
    by_color = {}
    for kc, kw, vc, vw in pairs:
        by_color.setdefault(kc, ({}, vc))[0][kw] = vw
        assert by_color[kc][1] == vc, "mixed value colors for one key color"
    seqs, col = {tuple(target)}, tcol
    for _ in range(4):
        if col == ecol:
            break
        legend, vc = by_color[col]
        seqs = set().union(*(tokenize(s, legend) for s in seqs)) if seqs else set()
        col = vc
    assert col == ecol, "no translation path"
    final = {s for s in seqs if len(s) == N}
    if not final:
        raise RuntimeError("no tokenization of right length")
    if len(final) > 1:
        print(f"WARNING: {len(final)} translations, picking one")
    return list(sorted(final)[0])

def plan_and_run(res):
    grid = to_grid(res)
    leginfo, target, current, slots, sel = parse(grid)
    N = len(slots)
    desired = translate(leginfo, target, N)
    cyc = find_cycle(list(current) + list(desired))
    if cyc is None:
        print("learning cycle...")
        cyc = [current[sel]]
        while True:
            r = send([["step", "ACTION1", "full"]])[0]
            grid = to_grid(r)
            leginfo, target, current, slots, sel = parse(grid)
            bm = current[sel]
            if bm == cyc[0]:
                break
            cyc.append(bm)
            if len(cyc) > 12:
                raise RuntimeError("no cycle")
        save_cycle(cyc)
        res = r
        desired = translate(leginfo, target, N)
    idx = {g: i for i, g in enumerate(cyc)}
    L = len(cyc)
    need = [i for i in range(N) if current[i] != desired[i]]
    if not need:
        print("already matches?!")
        return res
    def mc(a, b):
        d = (b - a) % N
        return min(d, N - d)
    # nearest-neighbor + brute force if small
    best = None
    if len(need) <= 8:
        for perm in itertools.permutations(need):
            pos, mv = sel, 0
            for s in perm:
                mv += mc(pos, s); pos = s
            if best is None or mv < best[0]:
                best = (mv, perm)
    mv, perm = best
    acts, pos = [], sel
    for s in perm:
        d = (s - pos) % N
        acts += [["step", "ACTION4"]] * d if d <= N - d else [["step", "ACTION3"]] * (N - d)
        pos = s
        d2 = (idx[desired[s]] - idx[current[s]]) % L
        acts += [["step", "ACTION1"]] * d2 if d2 <= L - d2 else [["step", "ACTION2"]] * (L - d2)
    acts[-1] = acts[-1] + ["full"]
    print(f"plan: {len(acts)} actions (moves {mv})")
    results = send(acts, timeout=600)
    final = results[-1]
    if "error" in final:
        print(json.dumps(final)); raise SystemExit(1)
    print({k: final[k] for k in ("state", "levels", "count")})
    return final

def last_full():
    r = json.loads((SCR / "res.json").read_text())
    for res in reversed(r["results"]):
        if isinstance(res, dict) and "full" in res:
            return res

if __name__ == "__main__":
    res = last_full()
    while res["state"] == "NOT_FINISHED":
        res = plan_and_run(res)
    print("DONE:", res["state"], "levels", res["levels"])
