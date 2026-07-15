import subprocess

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return result.stdout.strip()

# Get current state
state = run_cmd("python bridge/play.py state")
print("Current state (Level 1):")
print(state)
print()

# Try clicking on different positions
test_positions = [
    (40, 30),  # c4 position
    (30, 30),  # c9 position
    (35, 30),  # between them
    (40, 20),  # below c4
    (30, 20),  # below c9
    (50, 30),  # right of c4
    (20, 30),  # left of c9
]

for r, c in test_positions:
    print(f"=== Try click ({r}, {c}) ===")
    
    result = run_cmd(f"python bridge/play.py act click {r} {c}")
    lines = result.split('\n')
    
    # Find relevant output lines
    for line in lines:
        if 'moved' in line or 'level' in line or 'score_signal' in line:
            print(line)
    
    state = run_cmd("python bridge/play.py state")
    state_lines = state.split('\n')
    print(f"Status: {state_lines[1]}")
    print()

