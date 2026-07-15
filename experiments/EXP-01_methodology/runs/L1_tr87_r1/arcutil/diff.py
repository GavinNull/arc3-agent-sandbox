"""Grid diffing and compact human/agent-readable summaries.

All summaries respect BYTES_PER_ACTION_STDOUT; raw grids never appear.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from . import BYTES_PER_ACTION_STDOUT
from .objects import background_color, extract_objects

BULK_CHANGE_FRACTION = 0.30


def grid_diff(before: np.ndarray, after: np.ndarray) -> dict:
    """Structured object-level diff between two grids.

    Returns dict with keys: moved, added, removed, recolored, bulk_change, changed_cells.
    Object ids here are local per-diff (matching is between the two grids only).
    """
    if before.shape != after.shape:
        return {"moved": [], "added": [], "removed": [], "recolored": [],
                "bulk_change": {"note": f"shape {before.shape}->{after.shape}"},
                "changed_cells": int(before.size)}

    changed = int(np.count_nonzero(before != after))
    result = {"moved": [], "added": [], "removed": [], "recolored": [],
              "bulk_change": None, "changed_cells": changed}
    if changed == 0:
        return result
    if changed > BULK_CHANGE_FRACTION * before.size:
        mask = before != after
        rows = np.where(mask.any(axis=1))[0]
        cols = np.where(mask.any(axis=0))[0]
        pairs = Counter(zip(before[mask].tolist(), after[mask].tolist()))
        (df, dt), _ = pairs.most_common(1)[0]
        result["bulk_change"] = {
            "rows": [int(rows[0]), int(rows[-1])],
            "cols": [int(cols[0]), int(cols[-1])],
            "dominant": [int(df), int(dt)],
        }
        return result

    bg = background_color(before)
    objs_b = extract_objects(before, bg)
    objs_a = extract_objects(after, bg)

    # Only consider objects overlapping changed cells to keep diffs small.
    mask = before != after
    def touches(o):
        return any(mask[r, c] for r, c in o.cells)
    objs_b = [o for o in objs_b if touches(o)]
    objs_a = [o for o in objs_a if touches(o)]

    used_a = set()
    # 1. moved: same color+shape, different position
    for ob in list(objs_b):
        cands = sorted(
            (abs(oa.top_left[0] - ob.top_left[0]) + abs(oa.top_left[1] - ob.top_left[1]), i)
            for i, oa in enumerate(objs_a)
            if i not in used_a and oa.color == ob.color and oa.shape_hash == ob.shape_hash
        )
        if cands:
            _, i = cands[0]
            oa = objs_a[i]
            used_a.add(i)
            objs_b.remove(ob)
            if oa.top_left != ob.top_left:
                result["moved"].append({"color": ob.color, "shape": "%dx%d" % ob.size,
                                        "from": list(ob.top_left), "to": list(oa.top_left)})
    # 2. recolored: same shape+position, different color
    for ob in list(objs_b):
        for i, oa in enumerate(objs_a):
            if i in used_a:
                continue
            if oa.shape_hash == ob.shape_hash and oa.top_left == ob.top_left and oa.color != ob.color:
                used_a.add(i)
                objs_b.remove(ob)
                result["recolored"].append({"shape": "%dx%d" % ob.size, "at": list(ob.top_left),
                                            "from": ob.color, "to": oa.color})
                break
    # 3. leftovers
    for ob in objs_b:
        result["removed"].append({"color": ob.color, "shape": "%dx%d" % ob.size,
                                  "at": list(ob.top_left)})
    for i, oa in enumerate(objs_a):
        if i not in used_a:
            result["added"].append({"color": oa.color, "shape": "%dx%d" % oa.size,
                                    "at": list(oa.top_left)})
    return result


def _fmt_items(kind: str, items: list, limit: int = 4) -> str:
    parts = []
    for it in items[:limit]:
        oid = ("obj%s " % it["id"]) if it.get("id") else ""
        if kind == "moved":
            parts.append("%sc%d %s (%d,%d)->(%d,%d)" % (oid, it["color"], it["shape"],
                         it["from"][0], it["from"][1], it["to"][0], it["to"][1]))
        elif kind == "recolored":
            parts.append("%s%s @(%d,%d) c%d->c%d" % (oid, it["shape"], it["at"][0], it["at"][1],
                         it["from"], it["to"]))
        else:
            parts.append("%sc%d %s @(%d,%d)" % (oid, it["color"], it["shape"], it["at"][0], it["at"][1]))
    if len(items) > limit:
        parts.append("+%d more" % (len(items) - limit))
    return ", ".join(parts) if parts else "none"


def summarize_transition(t: int, level: int, actions_this_level: int, budget_note: str,
                         action_label: str, diff: dict, hash_before: str, hash_after: str,
                         level_change, score_signal, prediction_note: str = "") -> str:
    """Render one-action summary, truncated to BYTES_PER_ACTION_STDOUT."""
    no_op = diff["changed_cells"] == 0
    lines = ["[t=%03d L%d a=%d%s] %s" % (t, level, actions_this_level, budget_note, action_label)]
    if diff.get("bulk_change"):
        b = diff["bulk_change"]
        if "note" in b:
            lines.append("  bulk_change: %s" % b["note"])
        else:
            lines.append("  bulk_change: rows %d-%d cols %d-%d (dominant c%d->c%d)"
                         % (b["rows"][0], b["rows"][1], b["cols"][0], b["cols"][1],
                            b["dominant"][0], b["dominant"][1]))
    elif not no_op:
        for kind in ("moved", "removed", "recolored", "added"):
            if diff[kind]:
                lines.append("  %-9s %s" % (kind + ":", _fmt_items(kind, diff[kind])))
    lines.append("  no_op: %s | hash %s->%s | level: %s | score_signal: %s%s"
                 % (str(no_op).lower(), hash_before, hash_after,
                    level_change if level_change else "unchanged",
                    score_signal if score_signal else "none",
                    (" | " + prediction_note) if prediction_note else ""))
    out = "\n".join(lines)
    if len(out.encode("utf-8")) > BYTES_PER_ACTION_STDOUT:
        enc = out.encode("utf-8")[: BYTES_PER_ACTION_STDOUT - 14]
        out = enc.decode("utf-8", errors="ignore") + "…[truncated]"
    return out
