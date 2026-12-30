# RFC 01: Simplest shot first

Branch: `shot-order`
Status: Done
Date: 2026-12-29

## Goal

List pots the way a player would choose them: fewest cushions first. Today they
are ordered by forgiveness, so cushion shots push the straight pots out of sight.

Cushions counted: those the white touches before the red, plus those the red
touches before it drops. A straight pot counts 0.

## Done when

- [x] "Find shot" lists pots with 0 cushions first, then 1, then 2, and so on.
- [x] From the reset position, the top two are straight pots into the far corners.
- [x] Each shot shows its pocket and cushion count, not a forgiveness number.
- [x] No two entries have both the same pocket and the same cushion count.

## Plan

1. `engine/play.py`: also count the cushions the red touches.
2. `search/`: order by cushion count; check count and pocket in `pooltool`.
3. `viewer/shots.js`: show "pocket · cushions" on each entry.
4. Tests for the order.

## Risks

- Forgiveness is still used, unseen, to pick among shots with the same pocket and
  cushion count. Otherwise the list could show one that only pots at an exact angle.
- A pot that brushes a pocket jaw counts as 1 cushion.

## Result

Built as planned, plus: a pot where the white hits the red twice is listed after
all the others. 13 tests pass. From the reset position the first two entries are
straight pots into the far corners. The page was not checked by Claude.
