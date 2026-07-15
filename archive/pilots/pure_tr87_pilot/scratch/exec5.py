"""Feedback-driven executor for level 5: fully reactive single-step loop."""
import json
from send import send
from solver2 import to_grid, last_full
from solver5 import parse5

res = last_full()
grid = to_grid(res)
panels, top, bot, sel = parse5(grid)
T, B = top["glyphs"], bot["glyphs"]
H, I = panels[1]["glyphs"]
desired = {
    0: (T[0],),
    2: (I,),
    5: (I, H),
    7: (B[0],),
    8: (T[1],),
    11: (B[2],),
}
steps = 0
stall = 0
last_panel_state = None
while steps < 70:
    need = [i for i in desired if tuple(panels[i]["glyphs"]) != desired[i]]
    if not need:
        print("all edits done; state:", res["state"], "levels", res["levels"])
        break
    act = "ACTION1" if sel in need else "ACTION4"
    r = send([["step", act, "full"]])[0]
    steps += 1
    res = r
    if r["state"] != "NOT_FINISHED":
        print("STATE:", r["state"], "levels", r["levels"], "steps", steps)
        break
    grid = to_grid(r)
    panels, top, bot, sel = parse5(grid)
    print(steps, act, "sel->", sel, "need:", [i for i in desired if tuple(panels[i]['glyphs']) != desired[i]])
print("end. steps used:", steps)
