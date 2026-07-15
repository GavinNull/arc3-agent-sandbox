import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
from view import load, render

for act_name in ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]:
    f0 = wrapper.do_reset()
    h0 = wrapper._hash_grid(f0.grids[-1])
    f1 = wrapper.act(act_name)
    h1 = wrapper._hash_grid(f1.grids[-1])
    print("=====", act_name, "=====")
    print("BEFORE"); print(render(load(h0), (38,58,0,64)))
    print("AFTER"); print(render(load(h1), (38,58,0,64)))
