"""Persistent history log for gridenv interactions. Pure stdlib, Windows-safe."""
import json
from pathlib import Path

HIST_PATH = Path(__file__).resolve().parent / "history.jsonl"


def append(entry: dict) -> None:
    with open(HIST_PATH, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")


def load_all() -> list:
    if not HIST_PATH.exists():
        return []
    out = []
    with open(HIST_PATH, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
