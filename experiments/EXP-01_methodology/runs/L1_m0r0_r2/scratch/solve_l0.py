import ast
from pathlib import Path

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    idx = text.index("[")
    grid = ast.literal_eval(text[idx:].strip())
    return grid

grid = load_grid(r"C:\Users\12729\Desktop\arc3-bench\experiments\EXP-01_methodology\runs\L1_m0r0_r2\scratch\frame4.txt")

def cell_open(r, c):
    # a lattice anchor (r,c) is "open" as a spot for the 5x5 block if all cells
    # in [r,r+5)x[c,c+5) are color 5 (floor)
    for i in range(r, r+5):
        for j in range(c, c+5):
            if grid[i][j] not in (5, 10):
                return False
    return True

anchors = [r for r in range(9, 55, 5)]
cols = [c for c in range(9, 50, 5)]

lattice = set()
for r in anchors:
    for c in cols:
        if cell_open(r, c):
            lattice.add((r, c))

print("lattice size", len(lattice))

# adjacency: moves of +-5 in row or col
def neighbors(pos):
    r, c = pos
    for dr, dc in [(-5,0),(5,0),(0,-5),(0,5)]:
        np = (r+dr, c+dc)
        if np in lattice:
            yield np

# current positions (from state at t=33)
posA = (9, 29)   # obj#32 (obj4-lineage)
posB = (39, 44)   # obj#33 (obj3-lineage)

import sys
targetA = (49, 39)  # obj4 original
targetB = (49, 19)  # obj3 original

from collections import deque

# joint BFS over (posA,posB) with action set: for each action, both move (or stay if blocked)
# action definitions relative to "role": posA takes role based on which original obj (3 or4)
# From observations: ACTION1/2 same for both (up/down). ACTION3/4 mirrored between them.
# We need to figure which of posA,posB is "obj3-like" vs "obj4-like".
# obj3: ACTION3=-5col, ACTION4=+5col
# obj4: ACTION3=+5col, ACTION4=-5col
# From logs: at t22 ACTION4 moved obj#3 (9,19)->(9,24) [+5] and obj#4 (14,49)->(14,44)[-5]
# So "A-role"=obj3 moves +5 on ACTION4, -5 on ACTION3
# "B-role"=obj4 moves -5 on ACTION4, +5 on ACTION3
# We need to track which physical block is which role. Let's just say posA is obj3-role, posB is obj4-role
# (need to verify from history which one is which - posA is the one that ended up further left after ACTION4 moves, i.eess moves -5 = obj4 role... let's recheck: at t28 ACTION4: obj#32 (9,29)->(9,24) that's -5 = obj4-role. obj#33 stayed (blocked, would need +5 to (9,49) but blocked by wall/edge).
# So obj#32 = obj4-role (posA currently (9,24) IS obj#32) -> A = obj4-role
# obj#33 = obj3-role (posB currently (19,44)) -> B = obj3-role

def apply_action(state, action):
    a, b = state
    ar, ac = a
    br, bc = b
    na, nb = a, b
    if action == 'UP':
        cand_a = (ar-5, ac)
        cand_b = (br-5, bc)
    elif action == 'DOWN':
        cand_a = (ar+5, ac)
        cand_b = (br+5, bc)
    elif action == 'LEFT_A':  # ACTION3: A(obj4-role) +5, B(obj3-role) -5
        cand_a = (ar, ac+5)
        cand_b = (br, bc-5)
    elif action == 'RIGHT_A':  # ACTION4: A -5, B +5
        cand_a = (ar, ac-5)
        cand_b = (br, bc+5)
    if cand_a in lattice:
        na = cand_a
    if cand_b in lattice:
        nb = cand_b
    return (na, nb)

actions = ['UP','DOWN','LEFT_A','RIGHT_A']
action_names = {'UP':'ACTION1','DOWN':'ACTION2','LEFT_A':'ACTION3','RIGHT_A':'ACTION4'}

start = (posA, posB)
target = (targetA, targetB)

visited = {start: None}
q = deque([start])
found = None
while q:
    cur = q.popleft()
    if cur == target:
        found = cur
        break
    for act in actions:
        nxt = apply_action(cur, act)
        if nxt == cur:
            continue
        if nxt not in visited:
            visited[nxt] = (cur, act)
            q.append(nxt)

if found is None:
    print("NOT FOUND")
else:
    path = []
    cur = found
    while visited[cur] is not None:
        prev, act = visited[cur]
        path.append(act)
        cur = prev
    path.reverse()
    print("path len", len(path))
    print([action_names[a] for a in path])
