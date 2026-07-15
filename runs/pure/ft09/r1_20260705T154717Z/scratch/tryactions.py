import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

f = gridenv.reset()
for a in ["ACTION1","ACTION2","ACTION3","ACTION4","ACTION5"]:
    try:
        f = gridenv.step(a)
        print(a, "state", f.state, "avail", f.available_actions, "levels", f.levels_completed)
    except Exception as e:
        print(a, "ERROR", e)
