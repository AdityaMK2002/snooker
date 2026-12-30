"""Find the simplest ways to pot the red from a position."""
import time

import numpy as np
import pooltool as pt

from engine import play, setup
from search import grid, rank
from sim.shot import build

FAN_BINS = 720
MISS, HIT, POT = 0, 1, 2
CANDIDATES = 200      # pots scored for each route
NEAR_MISSES = 1500
NEAR_POCKET = 0.15
SHOWN = 8
TRIES = 20
NAMES = {"lb": "bottom left", "lc": "middle left", "lt": "top left",
         "rb": "bottom right", "rc": "middle right", "rt": "top right"}


def _near_misses(world, shots, results):
    """Shots that hit the red and left it close to a pocket."""
    missed = (results[:, play.HIT] > 0) & (results[:, play.RED_POTTED] == 0)
    red = results[missed][:, [play.RED_X, play.RED_Y]]
    gap = np.full(len(red), np.inf)
    for x, y, _ in world.pockets:
        gap = np.minimum(gap, np.hypot(red[:, 0] - x, red[:, 1] - y))
    order = np.argsort(gap)[:NEAR_MISSES]
    order = order[gap[order] < NEAR_POCKET]
    return shots[missed][order], gap[order]


class Search:
    def __init__(self, white, red, step=grid.COARSE_STEP):
        self.white, self.red = np.array(white, float), np.array(red, float)
        self.step = step
        self.world = setup.world()
        self.strikes = setup.strikes(grid.SPINS, grid.POWERS)
        self.tried = 0

    def run(self, shots, powers=None):
        strikes = self.strikes if powers is None else setup.strikes(grid.SPINS, powers)
        self.tried += len(shots)
        return play.play_many(self.white, self.red, strikes, shots, self.world)

    def coarse(self):
        """Return the fan, the pots (shots and results) and the near misses."""
        fan = np.full(FAN_BINS, MISS, dtype=np.int8)
        pots, outcomes, near, gaps = [], [], [], []
        for shots in grid.coarse_batches(self.step):
            results = self.run(shots)
            bins = (shots[:, 0] * FAN_BINS / 360).astype(int) % FAN_BINS
            for code, mask in ((HIT, results[:, play.HIT] > 0), (POT, rank.is_good(results))):
                fan[bins[mask]] = np.maximum(fan[bins[mask]], code)
            good = rank.is_good(results)
            pots.append(shots[good])
            outcomes.append(results[good])
            close, gap = _near_misses(self.world, shots, results)
            near.append(close)
            gaps.append(gap)
        near, gaps = np.concatenate(near), np.concatenate(gaps)
        return fan, (np.concatenate(pots), np.concatenate(outcomes)), near[np.argsort(gaps)[:NEAR_MISSES]]

    def zoom(self, near):
        """Pots between the coarse angles around near misses, with their results."""
        if not len(near):
            return near, np.empty((0, play.COLUMNS))
        shots = grid.around(near, self.step)
        results = self.run(shots)
        good = rank.is_good(results)
        return shots[good], results[good]

    def scored(self, pots):
        """Return (shot, forgiveness) for one route's pots, most forgiving first."""
        candidates = rank.spread(pots, CANDIDATES)
        scores = np.zeros(len(candidates))
        # Powers are nudged one strike power at a time to keep the table small.
        for index, power in enumerate(grid.POWERS):
            same = candidates[:, 2] == index
            if not same.any():
                continue
            rows = candidates[same].copy()
            rows[:, 2] = 0
            scores[same] = rank.forgiveness(rows, [power], self.run)
        order = np.argsort(-scores, kind="stable")
        return [(candidates[i], float(scores[i])) for i in order]


def _route(white, red, shot):
    """Play the shot in pooltool, which has the final say.

    Returns (kissed, cushions, pocket) for a pot, otherwise None.
    """
    system = build(white, red, shot["aim"], shot["power"], shot["side"], shot["top"])
    pt.simulate(system, inplace=True)
    if (system.balls["red"].state.s != pt.constants.pocketed
            or system.balls["white"].state.s == pt.constants.pocketed):
        return None
    hits, cushions, pocket = 0, 0, None
    for event in system.events:
        kind = event.event_type
        if kind == pt.EventType.BALL_BALL:
            hits += 1
        elif kind in (pt.EventType.BALL_LINEAR_CUSHION, pt.EventType.BALL_CIRCULAR_CUSHION):
            cushions += event.ids[0] == "red" or hits == 0
        elif kind == pt.EventType.BALL_POCKET and event.ids[0] == "red":
            pocket = event.ids[1]
    return int(hits > 1), int(cushions), pocket


def _best_of_route(white, red, scored):
    """The most forgiving shot of a route that pooltool agrees pots."""
    for row, score in scored[:TRIES]:
        side, top = grid.SPINS[int(row[1])]
        shot = {"aim": round(float(row[0]), 3), "power": grid.POWERS[int(row[2])],
                "side": side, "top": top}
        route = _route(white, red, shot)
        if route:
            kissed, cushions, pocket = route
            return ((kissed, cushions, -score),
                    {**shot, "cushions": cushions, "pocket": NAMES[pocket]})
    return None


def simplest(search, white, red, pots, results):
    """One shot for each pocket and cushion count, fewest cushions first."""
    if not len(pots):
        return []
    found, which = rank.routes(results, search.world.pockets)
    levels = found[:, :2]
    ordered, taken = [], set()
    for level in np.unique(levels, axis=0):
        same = np.flatnonzero((levels == level).all(axis=1))
        best = [_best_of_route(white, red, search.scored(pots[which == group])) for group in same]
        for _, shot in sorted(filter(None, best), key=lambda pair: pair[0]):
            route = (shot["pocket"], shot["cushions"])
            if route not in taken:
                taken.add(route)
                ordered.append(shot)
        if len(ordered) >= SHOWN:
            break
    return ordered[:SHOWN]


def find_shots(white, red, step=grid.COARSE_STEP):
    start = time.perf_counter()
    search = Search(white, red, step)
    fan, (pots, results), near = search.coarse()
    more, more_results = search.zoom(near)
    shots = simplest(search, white, red,
                     np.concatenate([pots, more]), np.concatenate([results, more_results]))
    return {"shots": shots, "fan": fan.tolist(), "tried": search.tried,
            "seconds": round(time.perf_counter() - start, 1)}
