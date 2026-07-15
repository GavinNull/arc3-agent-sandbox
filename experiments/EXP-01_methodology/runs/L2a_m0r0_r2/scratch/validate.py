import json
from pathlib import Path
import model

HERE = Path(__file__).parent
wallmap = model.load_wallmap(HERE / "wallmap_ep3.txt")

entries = [json.loads(l) for l in open(HERE / "history3.jsonl", encoding="utf-8") if l.strip()]

# Only consider entries that have "blocks" (from session2.py); reconstruct sequential state.
cur_left = cur_right = None
fails = []
checked = 0
for e in entries:
    if "blocks" not in e:
        continue
    blocks = e["blocks"]
    if e["action"] == "RESET":
        if len(blocks) == 2:
            (c0lo, c0hi, r0lo, r0hi), (c1lo, c1hi, r1lo, r1hi) = blocks
            cur_left = (r0lo, c0lo)
            cur_right = (r1lo, c1lo)
        continue
    if cur_left is None:
        continue
    pred_left, pred_right = model.predict(wallmap, wallmap, cur_left, cur_right, e["action"])
    # actual
    if len(blocks) != 2:
        fails.append((e, "blocks!=2", blocks))
        continue
    (c0lo, c0hi, r0lo, r0hi), (c1lo, c1hi, r1lo, r1hi) = blocks
    act_left = (r0lo, c0lo)
    act_right = (r1lo, c1lo)
    checked += 1
    if pred_left != act_left or pred_right != act_right:
        fails.append((e["action"], "pred", (pred_left, pred_right), "actual", (act_left, act_right)))
    cur_left, cur_right = act_left, act_right

print(f"checked={checked} fails={len(fails)}")
for f in fails[:30]:
    print(f)
