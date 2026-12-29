# RFC 01: Realistic 3D table

Branch: `real-table`
Status: Approved
Date: 2026-12-29

## Goal

Replace the flat table and hand-written physics with a realistic 3D table in the
browser, driven by the `pooltool` physics library. This is the base that the
shot sweep and training will build on.

## Done when

- [ ] A 3D snooker table with wood, cloth, rounded cushions, pocket openings,
      lighting and shadows.
- [ ] Glossy balls that visibly roll and spin.
- [ ] A camera you can orbit, zoom, and switch to top view or cue view.
- [ ] You can set aim, power, strike point and cue angle.
- [ ] Shots can jump the white, and balls can leave the table.
- [ ] Spin passes between balls, and cushions are hit at their real height.
- [ ] One white and one red, placed anywhere.
- [ ] You have played a list of test shots and each looks right: stun, screw,
      follow, side off a cushion, thin cut, pocket jaw, jump.

## Plan

1. Set up `.venv` with Python 3.12 and install `pooltool-billiards`
   (`pooltool` does not support the 3.15 that is your default). Pin versions in
   `requirements.txt`.
2. First check, before building anything: does `pooltool` give a correct
   full-size snooker table, ball size and weight, and pockets? Report gaps to you.
3. `sim/`: a thin layer that runs a shot in `pooltool` and returns ball
   position and spin over time. Our own physics files are removed.
4. `viewer/`: a Three.js scene, one file each for table, balls, camera,
   controls and playback. A copy of Three.js is kept in the repo so the page
   works offline.
5. `tests/`: repeatability, a few known shots, and bad requests.
6. Time how many shots per second run on this Mac, for the sweep RFC.

## Not in this task

The shot sweep, the other balls, rules and machine learning.

## Risks

- `pooltool` values are mostly from pool. Snooker cloth, cushions and pockets
  may need tuning, and its pockets may be simpler than real ones.
- "Real" can only be proven against real measurements or videos of real shots.
- A library we don't control may be too slow for millions of shots; step 6 tells
  us early.
- Other option: our own 3D physics. Far more work, rejected on 2026-12-29.

## Result

Built as planned; waiting for the owner to judge the test shots.

- `pooltool` has a full-size snooker table and ball, with rounded pocket jaws.
- Its snooker sliding friction (0.5) stopped screw shots from coming back. We
  use 0.2, set in `sim/table.py`.
- Other values are its defaults and unchecked against a real table. Cushion
  friction (0.5) looks high.
- Speed: about 4 ms per shot on one core, so 8.1 million shots is about 9 hours
  on one core. The sweep needs a faster approach.
