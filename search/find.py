"""Find the most forgiving ways to pot the red from a position."""
import time

import numpy as np
import pooltool as pt

from engine import play, setup
from search import grid, rank
from sim.shot import build

FAN_BINS = 720
MISS, HIT, POT = 0, 1, 2
CANDIDATES = 3000
NEAR_MISSES = 1500
NEAR_POCKET = 0.15
SHOWN = 8


def _near_misses(world, shots, results):
    """Shots that hit the red and left it close to a pocket."""
    missed = (results[:, play.HIT] == 1) & (results[:, play.RED_POTTED] == 0)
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
        """Return the fan, the pots and the near misses."""
        fan = np.full(FAN_BINS, MISS, dtype=np.int8)
        pots, near, gaps = [], [], []
        for shots in grid.coarse_batches(self.step):
            results = self.run(shots)
            bins = (shots[:, 0] * FAN_BINS / 360).astype(int) % FAN_BINS
            for code, mask in ((HIT, results[:, play.HIT] == 1), (POT, rank.is_good(results))):
                fan[bins[mask]] = np.maximum(fan[bins[mask]], code)
            pots.append(shots[rank.is_good(results)])
            close, gap = _near_misses(self.world, shots, results)
            near.append(close)
            gaps.append(gap)
        near, gaps = np.concatenate(near), np.concatenate(gaps)
        return fan, np.concatenate(pots), near[np.argsort(gaps)[:NEAR_MISSES]]

    def zoom(self, near):
        """Look between the coarse angles around near misses."""
        if not len(near):
            return near
        shots = grid.around(near, self.step)
        return shots[rank.is_good(self.run(shots))]

    def best(self, pots):
        """Return (shot, forgiveness), the most forgiving and distinct first."""
        if not len(pots):
            return []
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


def _confirmed(white, red, shot):
    """Play the shot in pooltool, which has the final say."""
    system = build(white, red, shot["aim"], shot["power"], shot["side"], shot["top"])
    pt.simulate(system, inplace=True)
    return (system.balls["red"].state.s == pt.constants.pocketed
            and system.balls["white"].state.s != pt.constants.pocketed)


def find_shots(white, red, step=grid.COARSE_STEP):
    start = time.perf_counter()
    search = Search(white, red, step)
    fan, pots, near = search.coarse()
    pots = np.concatenate([pots, search.zoom(near)])
    shots = []
    for row, score in search.best(pots):
        side, top = grid.SPINS[int(row[1])]
        shot = {"aim": round(float(row[0]), 3), "power": grid.POWERS[int(row[2])],
                "side": side, "top": top, "forgiveness": round(score, 2)}
        # Skip shots that are only a hair different from one already listed.
        if any(abs(shot["aim"] - s["aim"]) < 0.5 for s in shots):
            continue
        if _confirmed(white, red, shot):
            shots.append(shot)
        if len(shots) == SHOWN:
            break
    return {"shots": shots, "fan": fan.tolist(), "tried": search.tried,
            "seconds": round(time.perf_counter() - start, 1)}
