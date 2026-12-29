"""Full-size snooker table, in metres. The origin is one corner of the cloth."""
from math import sqrt

LENGTH = 3.569
WIDTH = 1.778
BALL_RADIUS = 0.02625

CORNER_MOUTH = 0.086
MIDDLE_MOUTH = 0.105
JAW_RADIUS = 0.03
CORNER_CAPTURE = 0.05
MIDDLE_CAPTURE = 0.06
MIDDLE_SETBACK = 0.035

# Distance from the corner, or from the middle, to where a cushion ends.
CORNER_GAP = (CORNER_MOUTH + 2 * JAW_RADIUS) / sqrt(2) - JAW_RADIUS
MIDDLE_GAP = MIDDLE_MOUTH / 2 + JAW_RADIUS


def _rails():
    """Straight cushions as (axis, position, outward sign, start, end)."""
    half = LENGTH / 2
    rails = []
    for position, outward in ((0.0, -1), (WIDTH, 1)):
        rails.append((1, position, outward, CORNER_GAP, half - MIDDLE_GAP))
        rails.append((1, position, outward, half + MIDDLE_GAP, LENGTH - CORNER_GAP))
    for position, outward in ((0.0, -1), (LENGTH, 1)):
        rails.append((0, position, outward, CORNER_GAP, WIDTH - CORNER_GAP))
    return tuple(rails)


def _jaws():
    """Centres of the rounded cushion ends beside each pocket."""
    jaws = []
    for axis, position, outward, start, end in RAILS:
        behind = position + outward * JAW_RADIUS
        for along in (start, end):
            jaws.append((along, behind) if axis == 1 else (behind, along))
    return tuple(jaws)


RAILS = _rails()
JAWS = _jaws()

# A ball is potted when its centre comes within this radius: (x, y, radius).
POCKETS = (
    *((x, y, CORNER_CAPTURE) for x in (0.0, LENGTH) for y in (0.0, WIDTH)),
    (LENGTH / 2, -MIDDLE_SETBACK, MIDDLE_CAPTURE),
    (LENGTH / 2, WIDTH + MIDDLE_SETBACK, MIDDLE_CAPTURE),
)
