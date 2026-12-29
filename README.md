# Snooker

A snooker shot finder: simulate every shot, then suggest the best one.

## Goals

- Watch shots on a one-red table, then add full rules and a trained model.

## Layout

Folders are created when their first file is needed.

| Path | Purpose |
|---|---|
| `sim/` | Table physics |
| `engine/` | Fast copy of the physics, used only for searching |
| `search/` | Finds the best shots |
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

One white and one red on a 3D table, with `pooltool` physics. **Find shot** tries
every direction, 9 strike points and 25 powers (about 80 s on an M2 Max; longer the
first time). The ring around the white shows gold (pot), blue (hit) and grey (miss).

Checks: `.venv/bin/python -m engine.compare` (fast engine against `pooltool`) and
`.venv/bin/python -m search.brute` (search against every 0.001°).
