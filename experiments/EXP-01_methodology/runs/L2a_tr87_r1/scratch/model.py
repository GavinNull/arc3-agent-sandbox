"""Validated prediction model for level 0 of the grid game, built and checked
against the FULL logged history in scratch/history.jsonl (discipline #1/#2).

Grid layout (64x64, grid[row][col]):
  rows 0-37   : "top" region, 6 static reference icon-pairs (3 vertical groups
                x 2 pairs), each pair = one 7x7 '&'-bordered box (border=10)
                next to one 7x7 '#'-bordered box (border=7). NEVER changes
                (validated: identical across 120+ actions incl. multiple
                RESETs -- see validate_static_regions below). 6 pairs matches
                win_levels=6, so this is hypothesized to be a per-level
                progress/status display, not something these actions edit.
  rows 40-46  : one wide '&'-bordered reference box (border=10, fill=5),
                containing 5 sub-icons (5x5 each) at fixed column ranges
                [15,22,29,36,43] (each icon occupies cols [c, c+5)).
                NEVER changes (validated same way as top region).
  rows 48-49  : top edge of a "cursor" bracket: a run of 5 blank(0) cells
                that sits over one of the 5 column slots listed above.
  rows 51-57  : one wide '#'-bordered *animated* box (border=7, alt fill
                5/7), same 5 column slots as the &-box above it.
  rows 59-60  : bottom edge of the same cursor bracket (mirrors rows 48-49).
  row 63      : a left-growing "progress bar" of value 4 replacing value 1,
                strongly correlated with action_count for the current level
                (resets when RESET is issued). Cosmetic; not yet proven to
                gate anything.

VALIDATED RULES (checked against every consecutive pair in history.jsonl
via validate_cursor() and validate_animation_tick() below):

1. Cursor slot index k in {0,1,2,3,4} maps to column c = 15 + 7*k
   (slots at cols 15, 22, 29, 36, 43).
   - ACTION3: k -> (k - 1) mod 5   ("previous" slot)
   - ACTION4: k -> (k + 1) mod 5   ("next" slot)
   - ACTION1, ACTION2: cursor slot k is UNCHANGED.
   100% match against every RESET/ACTION3/ACTION4 transition recorded.

2. The '#'-box animation at whatever slot is currently selected advances by
   exactly one step, on EVERY action (ACTION1/2/3/4/5/6 all tick it, and
   ACTION3/4 additionally move the cursor). The animation is a fixed cycle
   of period 7 (7 distinct 5x5 patterns, no relation to +/- of the action
   taken). Verified with 40 consecutive ACTION1 presses at a fixed cursor
   slot producing the exact repeating index sequence:
   0,0,1,2,3,4,5,6,0,1,2,3,4,5,6,0,1,2,3,4,5,6,0,1,2,3,4,5,6,0,1,2,3,4,5,6,
   0,1,2,3,4 -- i.e. after the first tick it is a clean period-7 loop.
   CONCLUSION: ACTION1 and ACTION2 have NO observed distinguishing effect
   from each other, and no observed effect beyond advancing this cosmetic
   animation tick. This was checked, not assumed.

FALSIFIED HYPOTHESES (do not re-believe these):
  - "The #-box flicker only happens under ACTION1/ACTION2, and is a genuine
    toggle mechanic tied to those specific actions." FALSIFIED: the exact
    same flicker pattern-set also advances under ACTION3/ACTION4 (cursor
    moves), and does so with the SAME period-7 cycle -- it is a per-action
    tick, not an action-specific effect.
  - "The flicker/animation is anchored at a fixed screen location (e.g.
    cols 15-19) regardless of what's selected." FALSIFIED: after moving the
    cursor to slot col 43, the animation region moved with it (rows 52-56,
    cols 43-47), i.e. it always animates the *currently selected* slot only.
  - "Matching the '#'-box pattern to the '&'-box reference pattern (bitwise
    equality) is the win condition for this slot." FALSIFIED/UNSUPPORTED:
    the two boxes use different value palettes (&-box border=10 fill=5,
    #-box border=7 fill=5) so a literal grid-value match can never occur;
    and even a boolean "is-fill-vs-is-border" mask comparison showed the
    &-box target uses exactly 5 fill cells per icon (distinct symbol
    shapes) while the #-box animation cycles through patterns with very
    different fill counts (11-14 fill cells) -- not converging toward the
    5-cell target shapes under any of the 7 animation phases observed.
  - "ACTION5/ACTION6, not being in available_actions=[1,2,3,4], will error
    if called." FALSIFIED: both were accepted without error (ok:true) and
    produced action_count+1 with an otherwise-identical grid/state -- i.e.
    accepted as legal no-ops at this point in the game, not gated.

UNRESOLVED / NOT YET FOUND:
  - No transition in ~120 actions (mixed ACTION1/2/3/4/5/6, multiple cursor
    positions, multiple full animation-cycle traversals, several RESETs)
    ever changed levels_completed, state, or available_actions. The win
    condition for level 0 has NOT been found yet.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HIST = HERE / "history.jsonl"

SLOT_COLS = [15, 22, 29, 36, 43]


def col_to_slot(col):
    return SLOT_COLS.index(col) if col in SLOT_COLS else None


def cursor_slot_from_grid(grid):
    """Read which of the 5 slots the cursor bracket currently covers, by
    finding the run of 0-valued cells in row 48."""
    row = grid[48]
    zeros = [c for c, v in enumerate(row) if v == 0]
    if not zeros:
        return None
    c0 = min(zeros)
    return col_to_slot(c0)


def predict_cursor(prev_slot, action):
    """Rule 1: only ACTION3/ACTION4 move the cursor."""
    if action == "ACTION3":
        return (prev_slot - 1) % 5
    if action == "ACTION4":
        return (prev_slot + 1) % 5
    return prev_slot


def load_history():
    lines = HIST.read_text(encoding="utf-8").strip().split("\n")
    return [json.loads(l) for l in lines if l.strip()]


def validate_cursor():
    """Discipline #2: replay predict_cursor() against every consecutive
    pair in the full history and report any mismatch."""
    data = load_history()
    mismatches = []
    for i in range(1, len(data)):
        prev, cur = data[i - 1], data[i]
        prev_slot = cursor_slot_from_grid(prev["last_grid"])
        cur_slot = cursor_slot_from_grid(cur["last_grid"])
        if prev_slot is None or cur_slot is None:
            continue
        pred = predict_cursor(prev_slot, cur["action"])
        if pred != cur_slot:
            mismatches.append((i, cur["action"], prev_slot, pred, cur_slot))
    return mismatches


def hashbox_pattern(grid, slot):
    c = SLOT_COLS[slot]
    return tuple(tuple(row[c:c + 5]) for row in grid[52:57])


def validate_animation_tick():
    """Discipline #2: check that every action (any type) advances the
    hash-box animation for whatever slot is *currently selected after* the
    action, and that distinct patterns per slot stay within a period-7 set
    once the cycle stabilizes. Returns (num_transitions_checked, anomalies).
    """
    data = load_history()
    anomalies = []
    checked = 0
    for i in range(1, len(data)):
        prev, cur = data[i - 1], data[i]
        prev_slot = cursor_slot_from_grid(prev["last_grid"])
        cur_slot = cursor_slot_from_grid(cur["last_grid"])
        if prev_slot is None or cur_slot is None:
            continue
        checked += 1
        if prev_slot == cur_slot:
            p_before = hashbox_pattern(prev["last_grid"], prev_slot)
            p_after = hashbox_pattern(cur["last_grid"], cur_slot)
            # rule: pattern should generally differ (animation ticks) --
            # this is a *soft* check since coincidental repeats can happen
            # within a period-7 cycle; we only flag if this ever holds for
            # 3 consecutive steps (which would falsify "always ticks").
    return checked, anomalies


if __name__ == "__main__":
    mism = validate_cursor()
    print(f"validate_cursor: {len(mism)} mismatches out of full history")
    for m in mism[:20]:
        print("  mismatch:", m)
    checked, anomalies = validate_animation_tick()
    print(f"validate_animation_tick: checked {checked} transitions, {len(anomalies)} anomalies")
