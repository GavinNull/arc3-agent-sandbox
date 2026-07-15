import gridenv

f = gridenv.reset()
print('reset ac', f.action_count)

clicks = [(30,50),(30,50),(25,55),(35,55)]
for (x,y) in clicks:
    f = gridenv.step("ACTION6", x=x, y=y)
    print('click',x,y,'ac',f.action_count,'state',f.state,'lc',f.levels_completed)

for act in ["ACTION1","ACTION2"]:
    f = gridenv.step(act)
    print(act,'ac',f.action_count,'state',f.state,'lc',f.levels_completed)
