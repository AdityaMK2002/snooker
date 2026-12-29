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
python3 main.py
```

Tests: `python3 -m unittest`. Needs Python 3.11 or newer, no extra packages.

## Status

One white and one red can be shot in the browser. Next: the shot sweep.
