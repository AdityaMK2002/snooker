"""When a moving ball next touches something, within `end` seconds."""
from sim.motion import acceleration
from sim.roots import first_fall
from sim.table import BALL_RADIUS as R


def _within(dx, dy, vx, vy, ax, ay, distance, end):
    """First time a relative path comes within `distance` of the origin."""
    reach = (abs(vx) + abs(vy)) * end + (abs(ax) + abs(ay)) * end**2 / 2
    if abs(dx) > distance + reach or abs(dy) > distance + reach:
        return None
    return first_fall(
        (
            dx * dx + dy * dy - distance**2,
            2 * (dx * vx + dy * vy),
            vx * vx + vy * vy + dx * ax + dy * ay,
            vx * ax + vy * ay,
            (ax * ax + ay * ay) / 4,
        ),
        end,
    )


def ball_contact(one, two, end):
    ax1, ay1, _ = acceleration(one)
    ax2, ay2, _ = acceleration(two)
    return _within(
        one.x - two.x, one.y - two.y,
        one.vx - two.vx, one.vy - two.vy,
        ax1 - ax2, ay1 - ay2,
        2 * R, end,
    )


def point_contact(ball, x, y, distance, end):
    ax, ay, _ = acceleration(ball)
    return _within(ball.x - x, ball.y - y, ball.vx, ball.vy, ax, ay, distance, end)


def rail_contact(ball, rail, end):
    axis, position, outward, start, stop = rail
    ax, ay, _ = acceleration(ball)
    p, v, a = ((ball.x, ball.vx, ax), (ball.y, ball.vy, ay))[axis]
    gap = (outward * (position - p) - R, -outward * v, -outward * a / 2)
    time = first_fall(gap, end)
    if time is None:
        return None
    q, u, b = ((ball.y, ball.vy, ay), (ball.x, ball.vx, ax))[axis]
    along = q + u * time + b * time**2 / 2
    return time if start <= along <= stop else None
