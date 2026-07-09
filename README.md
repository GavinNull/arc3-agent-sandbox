# Ephemeral6

A sandboxed Claude Code workspace for playing [ARC-AGI-3](https://arcprize.org/arc-agi/3/)
grid puzzle games as a benchmark: the agent interacts with the game purely
through a CLI bridge, reasons about game rules from observed grid diffs, and
records every action for later analysis — no internet access, no peeking at
game source.

## Layout

```
CLAUDE.md              Instructions handed to the agent (command reference)
bridge/                 CLI + adapters that talk to the ARC-AGI-3 engine
  play.py               Entry point: open / state / act / batch / reset / ...
  adapter_base.py        Adapter interface
  adapter_local.py       Local (offline) engine adapter
  adapter_api.py         Remote ARC API adapter (scored runs)
arcutil/                Pure helper library for the agent's own reasoning
  objects.py             Connected-component / object tracking
  diff.py                Frame-to-frame diffing
  search.py               BFS/A* search over hypothesis step functions
  hypothesis.py           Hypothesis interface (id/scope/mask()/step())
  verify.py               Replay-based hypothesis verification
  budget.py, frame.py, log.py
.claude/
  settings.json          Locked-down permissions (scratch/-only writes, no net)
  hooks/guard.py          PreToolUse backstop: blocks/contaminates on
                          protected-path writes or network access attempts
environment_files/       (gitignored) game engine source, downloaded on first run
runs/                    (gitignored) per-run action logs
scratch/                 (gitignored) the only directory the agent may write to
```

## How it works

1. `python bridge/play.py open <game_id> --backend local` opens a game and
   starts a new run.
2. The agent explores with `act ACTION1..5` / `act click R C`, reading the
   summarized diff after each step (objects moved/added/removed/recolored).
3. The agent forms hypotheses about the underlying rules, and can verify them
   against history with `python -m arcutil.verify <run_dir> <hyp_dir>`, or
   guard a batch of actions with `batch plan.txt --guard H`.
4. Every action is appended to `runs/<game>/<timestamp>/transitions.jsonl`,
   so runs are fully replayable and auditable.

Requires the `arc-agi` / `arcengine` packages (ARC Prize Foundation,
MIT-licensed) — not vendored here. See https://github.com/arcprize for setup.

## Sandbox model

`.claude/settings.json` restricts writes to `scratch/` and denies
`WebFetch`/`WebSearch` outright. `.claude/hooks/guard.py` is a PreToolUse
backstop behind those rules: any write outside `scratch/`, or an attempted
network call, blocks the tool call and marks the run `runs/CONTAMINATED` (for
read/network attempts it just logs to `runs/ATTEMPTS.log` without failing the
run). This is what makes results comparable across runs — the agent can only
learn the game by playing it.

## License

The framework code in this repo (`bridge/`, `arcutil/`, hooks) has no
upstream license attached — treat it as all-rights-reserved unless the repo
owner adds one. The ARC-AGI-3 engine itself (`arc-agi`/`arcengine`, and any
game source under `environment_files/`) is MIT-licensed by the ARC Prize
Foundation and is not included here.
