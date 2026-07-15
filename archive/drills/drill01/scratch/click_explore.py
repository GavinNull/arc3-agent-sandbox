import subprocess

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
    return result.stdout.strip()

# Reset to start
run_cmd("python bridge/play.py reset")

# Get initial state
state = run_cmd("python bridge/play.py state")
print("Initial state:")
print(state)
print()

# Try clicking on different positions
test_positions = [
    (10, 10),  # c9 position
    (10, 20),  # c4 position
    (20, 15),  # midpoint between them
    (0, 0),    # corner
    (30, 30),  # far position
]

for r, c in test_positions:
    print(f"\n=== Click ({r}, {c}) ===")
    run_cmd("python bridge/play.py reset")
    
    result = run_cmd(f"python bridge/play.py act click {r} {c}")
    lines = result.split('\n')
    
    # Find the summary line
    for line in lines:
        if 'moved' in line or 'level:' in line:
            print(line)
    
    # Get the new state
    state = run_cmd("python bridge/play.py state")
    state_lines = state.split('\n')
    print(f"New state: {state_lines[1]}")

