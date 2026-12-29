# RFC 01: Game-style controls

Branch: `game-ui`
Status: Done
Date: 2026-12-29

## Goal

Replace the plain browser buttons with the game screens designed in
[Snooker game UI](https://claude.ai/artifact/G7YkbjbQfFM455NgnymLEp).

## Done when

- [x] The table fills the window, with the controls floating over it.
- [x] Views at the top right; test shots and reset at the top left.
- [x] Spin ball bottom left, aim and cue angle bottom centre, power and a round
      Shoot button bottom right.
- [x] Test shots open as a menu of cards.
- [x] A finished shot with a ball gone shows a result panel.
- [x] Power and spin update live, and everything that worked before still does.
- [x] Nothing overlaps at 1024×768 or on a full laptop screen.

## Plan

1. `viewer/index.html` and `viewer/style.css`: the new layout and look.
2. `viewer/controls.js`: power meter, aim and cue angle buttons, spin ball.
3. New `viewer/menu.js` and `viewer/result.js`: the test shot menu and the
   result panel.
4. A copy of the Barlow Condensed font (open licence) in `viewer/vendor/`, so
   the page still works offline.

The physics and server don't change.

## Choices to make

- The design has no "Put balls back" on the aim screen. It becomes "Play it
  again" on the result panel, plus a small button by Reset after any shot.
- Power is set by dragging the meter. Aim can still be typed or clicked on the
  cloth; hold the − and + buttons to step faster.

## Risks

- Panels can hide part of the table on small windows; the camera may need to
  pull back.

## Result

Built as designed. Checked in the browser at 1024×768 and 1680×1000.
In the angle view the panels sit over the table's legs and near edge on small
windows; turning or zooming the view clears them.
