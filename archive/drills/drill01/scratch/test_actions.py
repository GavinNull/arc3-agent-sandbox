import subprocess
import json

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return result.stdout.strip()

# Test each action one at a time
print("Testing each action to understand mechanics...\n")

for action in range(1, 7):
    print(f"--- Testing ACTION {action} ---")
    # Execute action
    result = run_cmd(f"python bridge/play.py act {action}")
    print(result)
    print()

