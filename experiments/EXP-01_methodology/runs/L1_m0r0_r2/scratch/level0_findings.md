# Level 0 findings (game_C)

Run: 20260715T071503Z. Actions used on level 0 so far: 75 (baseline 30, i.e. 2.5x).

## Confirmed mechanics
- 64x64 board, two 5x5 color-10 blocks (call them block-A = obj4-lineage, block-B = obj3-lineage,
  tracked across merge/split id churn by tracing move deltas).
- Anchors live on a lattice row,col == 4 (mod 5). Single connected maze region, 55 reachable
  lattice cells (rows 9-54, cols 9-49 roughly), verified via full-grid scan (scratch/scan.py) —
  no hidden exit or larger region at other mod-5 offsets.
- ACTION1/2 = up/down (+/-5 row) for both blocks identically.
- ACTION3/4 = left/right, MIRRORED between the two blocks (one moves +5 col on ACTION3, the
  other moves -5 col on ACTION3, and vice versa for ACTION4). Confirmed consistently across
  70+ actions with a working simulator (scratch/solve_l0.py) that exactly predicted engine
  behavior in every batch once role-mapping was correct.
- A single action command moves BOTH blocks simultaneously; a block that would move into a
  non-open (not-all-floor) 5x5 area simply stays (functions as an effective "wait" for that block).
- When two blocks become positionally adjacent (touching, no gap) they render as one merged
  connected component (e.g. a 5x10 or 10x5 object) - purely a rendering artifact, not a game
  state event.
- Exact full-overlap (both blocks targeting the identical anchor cell) is blocked by collision
  detection (no_op) — cannot stack them exactly on top of each other.
- ACTION5 = always a true no-op (never moves anything).
- ACTION6 = click(row,col): tested clicking on block centers, empty floor, and wall cells —
  no effect on blocks or level state in any case; only counts as a spent action.
- The color-0 "bars" growing at (0,*) and (63,0) each step are NOT a puzzle mechanic — they grow
  roughly-but-not-exactly 1 per action (sometimes skip a tick even on a real move, ticked once on
  a true ACTION5 no-op) and are best explained as a cosmetic action/frame counter or animation,
  unrelated to score_signal.
- No other grid colors ever appear besides {0 (chrome), 5 (floor), 10 (blocks), 11/12 (walls,
  cosmetically different halves only, confirmed static/never change).

## Hypotheses tested and REFUTED
1. **Exact swap**: drive block-A to block-B's original anchor (49,39) and block-B to block-A's
   original anchor (49,19) [i.e. the two blocks trade places]. Achieved exactly at t=46
   (obj#32@49,19 obj#33@49,39... actually achieved the swap target precisely per BFS plan).
   Result: level stayed 0/6, score_signal: none. REFUTED.
2. **Merge/adjacency**: bringing the two blocks into contact (adjacent, forming one connected
   10-colored shape) at multiple different locations during exploration. Never produced a
   score_signal or level change. REFUTED as sufficient condition on its own.
3. **Click interactions**: ACTION6 click on blocks/floor/walls — no effect observed. REFUTED as
   a relevant control for this level (at least for the cells tried).
4. **Counter-fill / stall win**: tested whether repeated no-ops advance the color-0 bar toward
   some full-bar win — growth is inconsistent with the action stream and appears unrelated to
   score_signal. Not pursued further (would require possibly 80+ more actions to fill to 64 with
   no evidence it's meaningful).

## In progress / not completed
- **Return-to-original hypothesis**: driving both blocks back to their own literal starting
  anchors (block-A/obj4-lineage -> (49,39), block-B/obj3-lineage -> (49,19), i.e. undo the net
  displacement entirely). A BFS-computed path exists (25-31 actions depending on start point) but
  was not completed — mid-execution a manual action-batch mistake (extra ACTION1 instead of a
  planned ACTION4) caused a divergence from the precomputed path, and completing the corrected
  path from the current position would require ~25 more actions, which would push total level-0
  actions to ~100 (over the 90-action / 3x-baseline checkpoint).

## Current state
- t=75 (actions_this_level=75/30 baseline), level 0/6, NOT_FINISHED, score_signal: none.
- Current block positions: obj#32 (block-A/obj4-lineage) @ (9,29); obj#33 (block-B/obj3-lineage)
  @ (39,44).
- No game-source insight available: environment_files/ (arc_agi/arcengine internals) is sandboxed
  and inaccessible per harness permissions — this must remain a purely empirical/black-box
  approach via bridge/play.py.

## RESOLVED (t=85, action 84/85 on level 0)
While executing the "return to original anchors" path, at t=84 the two blocks merged
(adjacent, forming 5x10 @ (9,34)) via ACTION3 (obj#32 9,29->9,34 merging with obj#33 9,44->
... wait actual: removed obj32@9,29 obj33@9,44, added merged obj82 5x10@(9,34)). This merge
alone did NOT trigger the level change (level stayed 0, consistent with earlier merge attempts
being insufficient). But pressing ACTION3 AGAIN immediately afterward (t=85) triggered
`level: 0->1` with a `bulk_change: rows 0-63 cols 0-63 (dominant c12->c15)` — i.e. the whole
board's dominant wall color changed and level advanced to 1.
Working theory: the win condition needed the merged 10-wide block to then attempt to move
further (i.e., successfully push/slide as a combined 5x10 entity), not just achieve momentary
adjacency. Total actions used to solve level 0: 85 (baseline 30, ~2.8x).

## Recommendation for next steps (not yet executed, pending direction)
1. Finish the "return to original anchors" test — it's the last "obvious" whole-block-position
   hypothesis and is already computed (scratch/solve_l0.py, ~25 actions from current position).
   This would land at ~100 total actions for level 0 (3.3x baseline) with a clear yes/no answer.
2. If that also fails: the win condition is likely NOT about final resting position/configuration
   of the two blocks at all. Next avenues: (a) test if the win requires a specific ORDER/PATH of
   cells visited (unlikely given no partial signal ever appeared); (b) test whether one block
   alone reaching a specific single lattice cell (independent of the other) matters, by parking
   one block in a corner and sweeping the other through several extreme/corner cells; (c)
   reconsider whether "swap" was close but needs an exact intermediate cell visited en route
   rather than final position.
3. Given cost so far, recommend a hard cap decision from the coordinator on whether to keep
   grinding past 100 actions on level 0, or accept it as stuck-and-report for now and see if
   later levels give clues (unlikely, since levels are independent per game structure notes).
