# Snooker

A snooker shot finder: simulate every shot, then suggest the best one.

## Goals

- Watch shots on a one-red table, then add full rules and a trained model.

## Layout

Folders are created when their first file is needed.

| Path | Purpose |
|---|---|
| `sim/` | Table physics |
| `viewer/` | Browser table |
| `tests/` | Automated checks |
| `docs/rfcs/` | One short plan per task |

## Working on it

The rules are in [CLAUDE.md](CLAUDE.md).

## Run it

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

Tests: `.venv/bin/python -m unittest`. Needs Python 3.12 (`pooltool` does not
support 3.15). The page uses a copy of [Three.js](viewer/vendor/LICENSE).

## Status

One white and one red on a 3D table, with `pooltool` physics. Next: judging the
test shots, then the shot sweep.
