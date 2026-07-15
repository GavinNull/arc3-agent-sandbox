"""Persistent driver: polls cmd.txt for commands, writes result to out.txt."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gridenv

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.txt"
OUT = HERE / "out.txt"
GRID = HERE / "grid.json"

HEXD = "0123456789abcdef"


def render(f):
    lines = []
    lines.append(f"state={f.state} levels={f.levels_completed}/{f.win_levels} "
                 f"actions={f.action_count} avail={f.available_actions} nframes={len(f.grids)}")
    g = f.grids[-1]
    prev = None
    count = 0
    for r in range(64):
        row = "".join(HEXD[g[r][c]] for c in range(64))
        if row == prev:
            count += 1
            continue
        if count:
            lines.append(f"   ... x{count} same")
        lines.append(f"{r:2d} {row}")
        prev = row
        count = 0
    if count:
        lines.append(f"   ... x{count} same")
    return "\n".join(lines)


def handle(line):
    parts = line.split()
    if not parts:
        return None
    if parts[0] == "quit":
        sys.exit(0)
    if parts[0] == "reset":
        f = gridenv.reset()
    elif parts[0] == "click":
        f = gridenv.step("ACTION6", x=int(parts[1]), y=int(parts[2]))
    elif parts[0] == "step":
        f = gridenv.step(parts[1])
    else:
        return f"unknown cmd: {line}"
    GRID.write_text(json.dumps(f.grids), encoding="utf-8")
    return render(f)


def main():
    f = gridenv.reset()
    GRID.write_text(json.dumps(f.grids), encoding="utf-8")
    OUT.write_text("READY baseline=" + json.dumps(gridenv.baseline())
                   + "\n" + render(f), encoding="utf-8")
    while True:
        if CMD.exists():
            try:
                text = CMD.read_text(encoding="utf-8")
            except OSError:
                time.sleep(0.05)
                continue
            CMD.unlink()
            results = []
            for line in text.strip().splitlines():
                try:
                    r = handle(line.strip())
                except SystemExit:
                    OUT.write_text("\n\n".join(results + ["QUIT"]), encoding="utf-8")
                    return
                except Exception as e:
                    r = f"ERROR on '{line}': {e!r}"
                if r:
                    results.append(f"> {line}\n{r}")
            OUT.write_text("\n\n".join(results), encoding="utf-8")
        time.sleep(0.05)


if __name__ == "__main__":
    main()
