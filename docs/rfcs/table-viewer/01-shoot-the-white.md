# RFC 01: Shoot the white

Branch: `table-viewer`
Status: Done
Date: 2026-12-29

## Goal

A browser table with one white and one red, where you set a shot and watch it.
It lets us judge the physics by eye before any search or training.

## Done when

- [x] `python main.py` opens a top-down table in the browser.
- [x] You can set aim (to 0.001 degree), power, and where the cue strikes the white.
- [x] The balls move with sliding, rolling, spin and cushion bounces.
- [x] A potted ball disappears, and a reset puts both balls back.
- [x] You can place the white and the red anywhere on the table.
- [x] The same shot always gives the same result.
- [x] Tests pass for collisions, cushions, pockets and repeatability.

## Plan

1. `sim/`: the physics, one file each for table sizes, ball motion, collisions,
   pockets and running a whole shot. It returns each ball's path. It knows
   nothing about the browser.
2. `viewer/`: a small local server and one page that draws the table and plays
   the path back.
3. `main.py`: starts the viewer.
4. `tests/`: checks for `sim/`.

The physics jumps from one event to the next (hit, bounce, pot, stop) instead
of stepping through tiny time slices. This is more exact and much faster, which
matters once we run millions of shots.

Table and ball sizes use full-size snooker values. Friction and bounce values
start from published estimates and are tuned by eye.

## Not in this task

The shot sweep and coloured fan (next RFC), the other balls, rules, and
any machine learning.

## Risks

- Pocket jaws are the hardest part to get right, and neighbouring shots scatter
  most there.
- Spin off cushions will only be approximate.
- Without real table measurements, "real physics" means believable, not proven.
- Other option: use the existing `pooltool` library. It saves work, but gives us
  less control over speed. We write our own unless you prefer it.

## Result

Built as planned. Physics and looks were judged not realistic enough; replaced
by the `real-table` task.
