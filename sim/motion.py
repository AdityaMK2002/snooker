"""How one ball moves between events: sliding, then rolling, then still."""
from math import copysign, cos, hypot, inf, radians, sin

from sim.table import BALL_RADIUS as R

GRAVITY = 9.81
SLIDING_FRICTION = 0.2
ROLLING_FRICTION = 0.012
SPIN_FRICTION = 0.044
MAX_CUE_SPEED = 7.0
MAX_TIP_OFFSET = 0.5  # as a share of the ball radius
STILL = 1e-6


def strike(ball, aim_degrees, power, side=0.0, top=0.0):
    """Hit the ball with a level cue. side > 0 is right, top > 0 is above centre."""
    speed = power * MAX_CUE_SPEED
    angle = radians(aim_degrees)
    ball.vx = speed * cos(angle)
    ball.vy = speed * sin(angle)
    spin = 5 * speed / (2 * R)
    ball.wx = -spin * top * sin(angle)
    ball.wy = spin * top * cos(angle)
    ball.wz = spin * side


def _slip(ball):
    """Velocity of the point touching the cloth."""
    return ball.vx - R * ball.wy, ball.vy + R * ball.wx


def is_moving(ball):
    return not ball.potted and (
        hypot(ball.vx, ball.vy) > STILL or hypot(*_slip(ball)) > STILL
    )


def acceleration(ball):
    """Return (ax, ay, seconds until this acceleration changes)."""
    if not is_moving(ball):
        return 0.0, 0.0, inf
    ux, uy = _slip(ball)
    slip = hypot(ux, uy)
    if slip > STILL:
        friction = SLIDING_FRICTION * GRAVITY
        return -friction * ux / slip, -friction * uy / slip, 2 * slip / (7 * friction)
    speed = hypot(ball.vx, ball.vy)
    friction = ROLLING_FRICTION * GRAVITY
    return -friction * ball.vx / speed, -friction * ball.vy / speed, speed / friction


def advance(ball, seconds):
    """Move the ball forward, no further than its next change of acceleration."""
    if ball.potted:
        return
    sliding = hypot(*_slip(ball)) > STILL
    ax, ay, _ = acceleration(ball)
    ball.x += ball.vx * seconds + ax * seconds**2 / 2
    ball.y += ball.vy * seconds + ay * seconds**2 / 2
    ball.vx += ax * seconds
    ball.vy += ay * seconds
    if sliding:
        ball.wx += 5 / (2 * R) * ay * seconds
        ball.wy -= 5 / (2 * R) * ax * seconds
    if not sliding or hypot(*_slip(ball)) <= STILL:
        ball.wx, ball.wy = -ball.vy / R, ball.vx / R
    lost = 5 * SPIN_FRICTION * GRAVITY / (2 * R) * seconds
    ball.wz = copysign(max(abs(ball.wz) - lost, 0.0), ball.wz)
    if hypot(ball.vx, ball.vy) <= STILL and hypot(*_slip(ball)) <= STILL:
        ball.vx = ball.vy = ball.wx = ball.wy = 0.0
