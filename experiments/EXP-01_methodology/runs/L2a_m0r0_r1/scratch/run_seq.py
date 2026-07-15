"""Send a sequence of actions to the running server, print concise summaries."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from send import send

actions = sys.argv[1:]
for a in actions:
    resp = send("step", a)
    grid = resp.pop("grid", None)
    print(resp["action_count"], a, resp["state"], resp["levels_completed"],
          resp["num_diff_cells"], resp["available_actions"])
    if resp["state"] != "NOT_FINISHED":
        print("STATE CHANGED:", resp["state"])
        break
