"""Which shots are tried."""
import numpy as np

# (side, top) as shares of the ball radius.
SPINS = ((0.0, 0.0), (0.0, 0.35), (0.0, -0.35), (0.35, 0.0), (-0.35, 0.0),
         (0.25, 0.25), (-0.25, 0.25), (0.25, -0.25), (-0.25, -0.25))
POWERS = tuple(float(p) for p in np.round(np.linspace(0.04, 1.0, 25), 4))
COARSE_STEP = 0.01   # degrees
ZOOM_STEP = 0.001
BATCH = 500_000


def coarse_batches(step=COARSE_STEP):
    """Every direction with every strike point and power, a batch at a time."""
    angles = np.arange(round(360 / step)) * step
    spins, powers = np.arange(len(SPINS)), np.arange(len(POWERS))
    per_angle = len(spins) * len(powers)
    pairs = np.array(np.meshgrid(spins, powers, indexing="ij")).reshape(2, -1).T
    for chunk in np.array_split(angles, max(1, len(angles) * per_angle // BATCH)):
        yield np.column_stack([np.repeat(chunk, per_angle), np.tile(pairs, (len(chunk), 1))])


def around(shots, half_width, step=ZOOM_STEP):
    """Finer angles either side of each shot."""
    offsets = np.arange(-round(half_width / step), round(half_width / step) + 1) * step
    out = np.repeat(shots, len(offsets), axis=0)
    out[:, 0] = (out[:, 0] + np.tile(offsets, len(shots))) % 360
    return out
