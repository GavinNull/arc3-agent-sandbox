import subprocess
import json
from pathlib import Path

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return result.stdout.strip()

# Test each action one at a time
print("Testing each action to understand mechanics...\n")

for action_name in ["ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5"]:
    print(f"=== Testing {action_name} ===")
    result = run_cmd(f"python bridge/play.py act {action_name}")
    print(result)
    print()

