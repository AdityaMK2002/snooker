"""What happens to velocity and spin when a ball hits something."""
from math import copysign, hypot

from sim.table import BALL_RADIUS as R

BALL_RESTITUTION = 0.95
CUSHION_RESTITUTION = 0.75
CUSHION_FRICTION = 0.14
# Stops a ball pressed against something from bouncing forever.
MIN_SEPARATION = 0.005


def off_cushion(ball, nx, ny):
    """Bounce off a cushion or jaw; (nx, ny) points from the ball into it."""
    tx, ty = -ny, nx
    into = ball.vx * nx + ball.vy * ny
    along = ball.vx * tx + ball.vy * ty
    slip = along + R * ball.wz
    grip = min(CUSHION_FRICTION * (1 + CUSHION_RESTITUTION) * abs(into),
               2 * abs(slip) / 7)
    kick = -copysign(grip, slip)
    along += kick
    away = max(CUSHION_RESTITUTION * into, MIN_SEPARATION)
    ball.vx = along * tx - away * nx
    ball.vy = along * ty - away * ny
    ball.wz += 5 * kick / (2 * R)


def between_balls(one, two):
    """Exchange speed along the line of centres. Spin is not passed on."""
    dx, dy = two.x - one.x, two.y - one.y
    length = hypot(dx, dy)
    nx, ny = dx / length, dy / length
    closing = (one.vx - two.vx) * nx + (one.vy - two.vy) * ny
    change = max((1 + BALL_RESTITUTION) * closing, closing + MIN_SEPARATION) / 2
    one.vx -= change * nx
    one.vy -= change * ny
    two.vx += change * nx
    two.vy += change * ny
