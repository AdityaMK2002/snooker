# RFC 01: Find the best shot (one white, one red)

Branch: `shot-sweep`
Status: Approved
Date: 2026-12-29

## Goal

Press a button and see the best way to pot the red from the current position,
with every direction shown as hit, pot or miss.

## Done when

- [ ] A "Find shot" button returns the best shots and can play each one.
- [ ] A coloured fan around the white shows hit, pot and miss by direction.
- [ ] Cushion-first shots are found, with any number of cushions.
- [ ] On three test positions, the search finds the same pots as a full brute
      force (one power and strike point, every 0.001°).
- [ ] A search takes under 2 minutes on the M2 Max.

## The search

1. Coarse: every 0.01° (36,000 directions) × 9 strike points × 25 powers
   = 8.1 million shots. Cue level, so no jump or swerve shots yet.
2. Zoom: every 0.001° around pots and near misses.
3. Rank: a pot with the white staying on the table, then by how forgiving it is,
   meaning how many neighbouring angles and powers also pot.

## Plan

1. Measure first. Today one shot takes about 4 ms, so step 1 needs about 9 hours
   on one core, or roughly 1 hour on all cores (estimate). Too slow.
2. Write a small, fast engine in `engine/` using Numba: flat shots, two balls
   only, all cores. `pooltool` stays the referee and the playback physics.
3. Test that both engines agree on thousands of random shots. Every shot shown
   to you is replayed in `pooltool` to confirm it.
4. `search/`: coarse pass, zoom, ranking.
5. `viewer/`: the button, the fan and the list of shots.

## Not in this task

Other balls, rules, looking more than one shot ahead, and machine learning.

## Risks

- The fast engine may not match `pooltool` closely enough, mostly at pocket
  jaws. Then we report the gap and decide again.
- 2 minutes is a target, not a promise, until the engine is measured.
- Physics is still unchecked against a real table, so "best" means best in the
  simulator.
- Other option: use `pooltool` alone with a coarser sweep (0.1°). Much less work,
  about 6 minutes a search (estimate), but it can miss narrow pots.

## Result

To be filled in when done.

## Results (2026-12-29)

- Fast engine against `pooltool`, 5,000 random shots: red potted agrees 99.9%,
  white potted 99.8%, both balls end within 1 cm 89%. Every shot shown is
  replayed in `pooltool` first.
- Search time on the M2 Max: about 70-100 s for 8.4 million shots.
- **Not met:** "same pots as brute force". At 0.001° on three positions the search
  missed about half of the pot windows (62 of 138). All missed windows are at most
  0.005° wide, too thin to play.

