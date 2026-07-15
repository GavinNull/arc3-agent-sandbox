import gridenv

TL=(25,50); TR=(35,50); C=(30,55); BL=(25,60); BR=(35,60)
top=(30,50); left=(25,55); right=(35,55); bottom=(30,60)

def attempt(cells, label):
    f = gridenv.reset()
    seq = [cells[0]] + cells
    for (x,y) in seq:
        f = gridenv.step("ACTION6", x=x, y=y)
    print(label, 'ac', f.action_count, 'state', f.state, 'lc', f.levels_completed)

attempt([TL,TR,C], 'corners-TLTRC')
attempt([TL,TR,BL,BR][:3], 'corners3')
attempt([C], 'center-only')
attempt([TL], 'TL-only')
