"""Run one shot through pooltool and return how the balls moved."""
from math import hypot, isfinite

import pooltool as pt

from sim.table import BALL_PARAMS, LENGTH, RADIUS, TABLE, WIDTH

FRAME_SECONDS = 1 / 120
MAX_CUE_SPEED = 6.0
MAX_TIP_OFFSET = 0.5  # as a share of the ball radius
MAX_ELEVATION = 60
BALL_NAMES = ("white", "red")


def _number(value, low, high):
    value = float(value)
    if not (isfinite(value) and low <= value <= high):
        raise ValueError(f"{value} is outside {low} to {high}")
    return value


def _position(point):
    return (_number(point[0], RADIUS, WIDTH - RADIUS),
            _number(point[1], RADIUS, LENGTH - RADIUS))


def _ball(name, xy):
    ball = pt.Ball(id=name, params=BALL_PARAMS)
    ball.state.rvw[0] = (*xy, RADIUS)
    return ball


def build(white, red, aim, power, side=0.0, top=0.0, elevation=0.0):
    """Set up a shot. side > 0 is right of centre, top > 0 is above it."""
    white, red = _position(white), _position(red)
    if hypot(white[0] - red[0], white[1] - red[1]) < 2 * RADIUS:
        raise ValueError("the balls overlap")
    side = _number(side, -MAX_TIP_OFFSET, MAX_TIP_OFFSET)
    top = _number(top, -MAX_TIP_OFFSET, MAX_TIP_OFFSET)
    if hypot(side, top) > MAX_TIP_OFFSET + 1e-9:
        raise ValueError("that far from the centre the cue would slip")
    cue = pt.Cue(cue_ball_id="white")
    cue.set_state(
        V0=_number(power, 0.01, 1) * MAX_CUE_SPEED,
        phi=_number(aim, -360, 360),
        theta=_number(elevation, 0, MAX_ELEVATION),
        a=-side,  # pooltool counts left as positive
        b=top,
    )
    balls = {name: _ball(name, xy) for name, xy in zip(BALL_NAMES, (white, red))}
    return pt.System(cue=cue, table=TABLE.copy(), balls=balls)


def play(**shot):
    """Return the duration and, for each ball, its state at every frame.

    A frame is [x, y, z, wx, wy, wz].
    """
    system = build(**shot)
    pt.simulate(system, inplace=True)
    pt.continuize(system, dt=FRAME_SECONDS, inplace=True)
    result = {"frameSeconds": FRAME_SECONDS, "balls": {}, "potted": [], "offTable": []}
    for name in BALL_NAMES:
        ball = system.balls[name]
        rvw, states, times = ball.history_cts.vectorize()
        result["balls"][name] = [[*r.round(5).tolist(), *w.round(3).tolist()]
                                 for r, _, w in rvw]
        result["duration"] = float(times[-1])
        if states[-1] == pt.constants.pocketed:
            result["potted"].append(name)
        elif states[-1] == pt.constants.off_table:
            result["offTable"].append(name)
    return result
