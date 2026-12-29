"""Order pots by how much they forgive a slightly wrong angle or power."""
import numpy as np

from engine import play

ANGLE_OFFSETS = np.arange(-10, 11) * 0.01  # degrees
POWER_OFFSETS = (-0.02, -0.01, 0.0, 0.01, 0.02)


def is_good(results):
    """The red goes in and the white stays on the table."""
    return (results[:, play.RED_POTTED] == 1) & (results[:, play.WHITE_POTTED] == 0)


def spread(shots, limit):
    """Keep a sample that covers different directions, strike points and powers."""
    keys = np.column_stack([np.round(shots[:, 0] / 0.2), shots[:, 1], shots[:, 2]])
    _, first = np.unique(keys, axis=0, return_index=True)
    chosen = shots[np.sort(first)]
    if len(chosen) > limit:
        chosen = chosen[np.linspace(0, len(chosen) - 1, limit).astype(int)]
    return chosen


def forgiveness(shots, powers, run):
    """Share of nearby angles and powers that also pot, for each shot.

    `run` takes shot rows and a list of powers and returns their results.
    """
    nudged = [float(np.clip(p + d, 0.01, 1.0)) for p in powers for d in POWER_OFFSETS]
    steps = len(ANGLE_OFFSETS) * len(POWER_OFFSETS)
    rows = np.repeat(shots, steps, axis=0)
    rows[:, 0] = (rows[:, 0] + np.tile(np.repeat(ANGLE_OFFSETS, len(POWER_OFFSETS)), len(shots))) % 360
    offsets = np.tile(np.arange(len(POWER_OFFSETS)), len(shots) * len(ANGLE_OFFSETS))
    rows[:, 2] = rows[:, 2] * len(POWER_OFFSETS) + offsets
    return is_good(run(rows, nudged)).reshape(len(shots), steps).mean(axis=1)
