import gridenv

def show(f, label):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==9]
    print(label, f.state, f.levels_completed, f.available_actions, 'nines', len(pts), (min(pts) if pts else None), (max(pts) if pts else None))

f = gridenv.reset()
show(f, 'RESET')
for a in ['ACTION1','ACTION2','ACTION3','ACTION4','ACTION1','ACTION1','ACTION2','ACTION2']:
    f = gridenv.step(a)
    show(f, a)
