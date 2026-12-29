"""The snooker table and ball, as pooltool defines them.

Coordinates are in metres: x runs across the table, y along it, z is up.
"""
import attrs
import pooltool as pt

TABLE = pt.Table.from_game_type(pt.GameType.SNOOKER)
# pooltool's snooker preset slides at 0.5, which kills screw shots before the
# white reaches the red. 0.2 is the usual measured value.
SLIDING_FRICTION = 0.2
BALL_PARAMS = attrs.evolve(
    pt.get_rack(pt.GameType.SNOOKER, TABLE)["white"].params, u_s=SLIDING_FRICTION
)

WIDTH = TABLE.w
LENGTH = TABLE.l
RADIUS = BALL_PARAMS.R


def _xy(point):
    return [float(point[0]), float(point[1])]


def layout():
    """Everything needed to draw the table the physics actually uses."""
    cushions = TABLE.cushion_segments
    return {
        "width": WIDTH,
        "length": LENGTH,
        "radius": RADIUS,
        "noseHeight": float(next(iter(cushions.linear.values())).p1[2]),
        "lines": [[_xy(c.p1), _xy(c.p2)] for c in cushions.linear.values()],
        "arcs": [[float(c.a), float(c.b), float(c.radius)]
                 for c in cushions.circular.values()],
        "pockets": [[*_xy(p.center), float(p.radius)]
                    for p in TABLE.pockets.values()],
    }
