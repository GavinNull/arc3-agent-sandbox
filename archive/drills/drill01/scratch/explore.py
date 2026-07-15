import subprocess
import json

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return result.stdout.strip()

# Reset to clean state
run_cmd("python bridge/play.py reset")

# Try some specific sequences to find a win
sequences = [
    # Try moving c9 to touch c4
    ["ACTION3", "ACTION3", "ACTION3", "ACTION3", "ACTION3"],  # left 5 times
    # Try moving c4
    ["ACTION1", "ACTION1", "ACTION1", "ACTION1", "ACTION1"],  # up 5 times
]

for i, seq in enumerate(sequences):
    # Reset before each attempt
    run_cmd("python bridge/play.py reset")
    
    print(f"\n=== Sequence {i+1}: {' -> '.join(seq)} ===")
    
    for action in seq:
        result = run_cmd(f"python bridge/play.py act {action}")
        # Extract just the summary line
        lines = result.split('\n')
        summary = [l for l in lines if 'moved' in l or 'no_op' in l or 'score_signal' in l]
        if summary:
            print(summary[0])
    
    # Check if we won
    state = run_cmd("python bridge/play.py state")
    if "WIN" in state or "GAME_OVER" in state:
        print(f"RESULT: Found winning condition!")
        print(state)
        break

