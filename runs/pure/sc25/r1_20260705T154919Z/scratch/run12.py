import gridenv

top=(30,50); left=(25,55); right=(35,55); bottom=(30,60)

def attempt(cells, label):
    f = gridenv.reset()
    seq = [cells[0]] + cells  # double-click first due to ignore-quirk
    for (x,y) in seq:
        f = gridenv.step("ACTION6", x=x, y=y)
    print(label, 'ac', f.action_count, 'state', f.state, 'lc', f.levels_completed)
    return f

attempt([left,right,bottom], 'exclude-top')
attempt([top,right,bottom], 'exclude-left')
attempt([top,left,bottom], 'exclude-right')
