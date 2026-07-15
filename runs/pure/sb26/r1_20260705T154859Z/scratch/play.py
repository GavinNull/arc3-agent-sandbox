import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find_slots(g):
    # find a row with pattern of 2's in 4 groups
    for r in range(64):
        row = g[r]
        idxs = [i for i,v in enumerate(row) if v==2]
        if len(idxs) >= 8:
            # group into clusters
            groups = []
            cur = [idxs[0]]
            for i in idxs[1:]:
                if i - cur[-1] <= 1:
                    cur.append(i)
                else:
                    groups.append(cur)
                    cur = [i]
            groups.append(cur)
            if len(groups) == 4:
                centers = [ (min(x)+max(x))//2 for x in groups]
                return r, centers
    return None, None

def find_queue(g):
    for r in range(64):
        row = g[r]
        idxs = [(i,v) for i,v in enumerate(row) if v not in (4,)]
        if len(idxs) >= 8:
            # group by contiguous same value
            groups = []
            cur = [idxs[0]]
            for i,v in idxs[1:]:
                if i - cur[-1][0] <= 1 and v == cur[-1][1]:
                    cur.append((i,v))
                else:
                    groups.append(cur)
                    cur = [(i,v)]
            groups.append(cur)
            # filter groups that are color blocks (not the "2" slot markers)
            colorgroups = [gr for gr in groups if gr[0][1] not in (2,3)]
            if len(colorgroups) == 4:
                centers = [ (gr[0][0]+gr[-1][0])//2 for gr in colorgroups]
                return r, centers
    return None, None

f = gridenv.reset()
rounds = 0
max_actions = 250
while f.state == 'NOT_FINISHED' and f.action_count < max_actions:
    g = f.grids[-1]
    srow, scenters = find_slots(g)
    qrow, qcenters = find_queue(g)
    if srow is None or qrow is None:
        print('no slots/queue found', srow, qrow, 'action_count', f.action_count)
        break
    print('round', rounds, 'slots@', srow, scenters, 'queue@', qrow, qcenters)
    for bx, sx in zip(qcenters, scenters):
        f = gridenv.step('ACTION6', x=bx, y=qrow)
        f = gridenv.step('ACTION6', x=sx, y=srow)
        if f.state != 'NOT_FINISHED':
            break
    rounds += 1
    print('after round', rounds, 'state', f.state, 'count', f.action_count, 'levels_completed', f.levels_completed)

print('FINAL', f.state, f.action_count, f.levels_completed, f.win_levels)
