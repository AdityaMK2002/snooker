"""Play a shot from strike to rest, jumping from one event to the next."""
from dataclasses import dataclass
from math import hypot, inf

from sim import bounce, contacts, motion
from sim.table import BALL_RADIUS as R
from sim.table import JAW_RADIUS, JAWS, POCKETS, RAILS

MAX_EVENTS = 5000


@dataclass
class Shot:
    frames: list  # (time, [(x, y, vx, vy, ax, ay, potted) per ball])
    duration: float
    hits: list  # pairs of ball numbers, in order
    cushions: list  # ball numbers, one per cushion or jaw bounce


def _frame(time, balls):
    states = []
    for ball in balls:
        ax, ay, _ = motion.acceleration(ball)
        states.append((ball.x, ball.y, ball.vx, ball.vy, ax, ay, ball.potted))
    return time, states


def _next_event(balls):
    """Return (seconds, kind, ball number, target), earliest first."""
    moving = {i for i, ball in enumerate(balls) if motion.is_moving(ball)}
    best = (min(motion.acceleration(balls[i])[2] for i in moving), "change", None, None)

    def keep(time, kind, index, target):
        nonlocal best
        if time is not None and time < best[0]:
            best = (time, kind, index, target)

    for i in moving:
        ball = balls[i]
        for j, other in enumerate(balls):
            # Count a pair of moving balls only once.
            if j != i and not other.potted and (j not in moving or j > i):
                keep(contacts.ball_contact(ball, other, best[0]), "ball", i, j)
        for rail in RAILS:
            keep(contacts.rail_contact(ball, rail, best[0]), "rail", i, rail)
        for x, y in JAWS:
            keep(contacts.point_contact(ball, x, y, R + JAW_RADIUS, best[0]),
                 "jaw", i, (x, y))
        for x, y, radius in POCKETS:
            keep(contacts.point_contact(ball, x, y, radius, best[0]), "pot", i, None)
    return best


def _resolve(shot, balls, kind, index, target):
    ball = balls[index]
    if kind == "ball":
        bounce.between_balls(ball, balls[target])
        shot.hits.append((index, target))
    elif kind == "rail":
        axis, _, outward, _, _ = target
        bounce.off_cushion(ball, outward if axis == 0 else 0, outward if axis == 1 else 0)
        shot.cushions.append(index)
    elif kind == "jaw":
        dx, dy = target[0] - ball.x, target[1] - ball.y
        length = hypot(dx, dy)
        bounce.off_cushion(ball, dx / length, dy / length)
        shot.cushions.append(index)
    elif kind == "pot":
        ball.potted = True
        ball.vx = ball.vy = ball.wx = ball.wy = ball.wz = 0.0


def play(balls):
    """Move the balls until all are still. Changes the balls in place."""
    shot = Shot([], 0.0, [], [])
    for _ in range(MAX_EVENTS):
        shot.frames.append(_frame(shot.duration, balls))
        if not any(motion.is_moving(ball) for ball in balls):
            return shot
        seconds, kind, index, target = _next_event(balls)
        assert seconds < inf
        for ball in balls:
            motion.advance(ball, seconds)
        shot.duration += seconds
        if kind != "change":
            _resolve(shot, balls, kind, index, target)
    raise RuntimeError("shot did not settle")
