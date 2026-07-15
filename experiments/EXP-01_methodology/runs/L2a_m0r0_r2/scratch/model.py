"""Prediction model for level-1 (and presumably similar levels).

Discovered mechanics (validated against scratch/history.jsonl):
- Two 5x5 "P" blocks (value 10) exist on the 64x64 grid: a LEFT block and a
  RIGHT block. They are NOT simple mirror images of each other -- they move
  independently against their own local wall layout, but respond to the SAME
  action simultaneously (one action moves both blocks).
- ACTION1 = up    (row decreases)
- ACTION2 = down  (row increases)
- ACTION3 = left  (col decreases)   [NOTE: earlier scratch/explore.py notes had this backwards]
- ACTION4 = right (col increases)
- ACTION5 = no-op (0 diffs observed every time)
- Movement per press: block attempts to move up to 5 pixels in the chosen
  direction, cell-by-cell, stopping the instant the next pixel would enter a
  wall cell (value 5). This matches: e.g. ACTION1 pressed repeatedly moved a
  block by exactly 5 rows while corridor was clear, then by less once a wall
  was close, then by 0 once flush against a wall.
- A harmless 2-pixel toggle in the diff (unrelated to block position) occurs
  intermittently even when nothing moves -- treated as animation/HUD noise
  and ignored by this model (we only predict block position, not those
  pixels).
"""

WALL = 5

def load_wallmap(path):
    """Load a text dump (as produced by scratch/session.py dump_grid) into a
    64x64 grid of raw cell values (ints), ignoring the current P block
    positions (we only care about wall layout, which is static)."""
    lines = open(path, encoding="utf-8").read().splitlines()[1:]
    sym_to_val = {'#': 5, 'a': 11, 'b': 12, '.': 0}
    grid = []
    for l in lines:
        row = []
        for ch in l:
            if ch == 'P':
                row.append(0)  # unknown floor under player; treat as passable
            else:
                row.append(sym_to_val.get(ch, 0))
        grid.append(row)
    return grid

def in_bounds(r, c):
    return 0 <= r < 64 and 0 <= c < 64

def block_can_occupy(wallmap, r, c):
    """Can a 5x5 block have its top-left corner at (r,c)?"""
    if not (in_bounds(r, c) and in_bounds(r + 4, c + 4)):
        return False
    for dr in range(5):
        for dc in range(5):
            if wallmap[r + dr][c + dc] == WALL:
                return False
    return True

DIRS = {
    "ACTION1": (-1, 0),
    "ACTION2": (1, 0),
    "ACTION3": (0, -1),
    "ACTION4": (0, 1),
}

def move_block(wallmap, r, c, action):
    """Predict new top-left (r,c) of a 5x5 block after one press of action,
    moving up to 5 px, stopping before hitting a wall."""
    if action not in DIRS:
        return (r, c)  # ACTION5 / ACTION6 / unknown -> no predicted change here
    dr, dc = DIRS[action]
    nr, nc = r, c
    for _ in range(5):
        tr, tc = nr + dr, nc + dc
        if block_can_occupy(wallmap, tr, tc):
            nr, nc = tr, tc
        else:
            break
    return (nr, nc)

def predict(wallmap_left, wallmap_right, left_rc, right_rc, action):
    """Full prediction function: (state, action) -> next state.
    state = (left_rc, right_rc); each rc = (row, col) of block top-left.
    """
    new_left = move_block(wallmap_left, left_rc[0], left_rc[1], action)
    new_right = move_block(wallmap_right, right_rc[0], right_rc[1], action)
    return new_left, new_right
