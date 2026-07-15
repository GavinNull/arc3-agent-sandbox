import gridenv, sys
chars='0123456789ABCDEF'
def show(g,r0,r1,c0,c1):
    for r in range(r0,r1):
        print(r, ''.join(chars[c] for c in g[r][c0:c1]))

f = gridenv.reset()
print('reset', f.state, f.available_actions)

cmds = sys.argv[1:]
i=0
while i < len(cmds):
    c = cmds[i]
    if c == 'click':
        x=int(cmds[i+1]); y=int(cmds[i+2])
        f = gridenv.step('ACTION6', x=x, y=y)
        i+=3
        print('click', x, y, f.state, f.available_actions)
    else:
        f = gridenv.step(c)
        i+=1
        print(c, f.state, f.available_actions)
show(f.grids[-1],0,64,0,68)
