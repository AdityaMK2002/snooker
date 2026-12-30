"""Check the search against every 0.001 degree, for one power and strike point."""
import numpy as np

from engine import play
from search import grid, rank
from search.find import Search

POSITIONS = (((0.6, 0.8), (0.9, 2.2)), ((0.889, 0.75), (1.4, 2.9)), ((1.2, 1.6), (0.4, 2.4)))
STRIKE, POWER = 0, 9


def windows(angles):
    """Group potting angles that sit next to each other."""
    groups = []
    for angle in np.sort(angles):
        if groups and angle - groups[-1][1] < 0.0015:
            groups[-1][1] = angle
        else:
            groups.append([angle, angle])
    return groups


def check(white, red):
    search = Search(white, red)
    rows = lambda angles: np.column_stack([angles, np.full(len(angles), STRIKE), np.full(len(angles), POWER)])
    every = rows(np.arange(360_000) * grid.ZOOM_STEP)
    truth = windows(every[rank.is_good(search.run(every)), 0])

    coarse = rows(np.arange(36_000) * grid.COARSE_STEP)
    results = search.run(coarse)
    from search.find import _near_misses
    near, _ = _near_misses(search.world, coarse, results)
    found = np.concatenate([coarse[rank.is_good(results), 0], search.zoom(near)[0][:, 0]])
    missed = [w for w in truth if not ((found >= w[0] - 5e-4) & (found <= w[1] + 5e-4)).any()]
    return truth, missed


if __name__ == "__main__":
    for white, red in POSITIONS:
        truth, missed = check(white, red)
        widths = [round(float(high - low), 3) for low, high in missed]
        print(f"white {white} red {red}: {len(truth)} pot windows, missed {len(missed)} (widths {widths})")
