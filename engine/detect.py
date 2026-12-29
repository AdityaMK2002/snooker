"""When each ball next does something. Built on pooltool's compiled maths."""
import numpy as np
import pooltool.constants as const
import pooltool.ptmath as ptmath
from numba import njit
from pooltool.evolution.event_based.detect import ball_ball, ball_cushion, ball_pocket, torus
from pooltool.evolution.event_based.detect.ball_position_polynomial import ball_position_polynomial
from pooltool.physics import utils
from pooltool.ptmath.roots import ABS_OR_REL_CUTOFF, ATOL, RTOL, core, quadratic
from pooltool.ptmath.roots import _quartic_numba as quartic


def _compiled(function):
    return function if hasattr(function, "py_func") else njit(cache=True)(function)


polynomial = _compiled(ball_position_polynomial)
sphere_quartic = _compiled(ball_ball.parabola_sphere_distance_quartic_coefficients)
circle_quartic = _compiled(ball_cushion.parabola_circle_distance_2d_quartic_coefficients)
approaching_root = _compiled(ball_ball.get_smallest_approaching_root)
line_root = _compiled(ball_cushion.select_ball_linear_cushion_segment_collision_root)
jaw_time = _compiled(ball_cushion.ball_vertical_cylinder_collision_time)
pocket_time = _compiled(ball_pocket.ball_pocket_collision_time)
flying_jaw_time = _compiled(torus.parabola_torus_contact_time)


@njit(cache=True)
def moving(state):
    return state == const.sliding or state == const.rolling or state == const.airborne


@njit(cache=True)
def change_time(rvw, state, w):
    """Seconds until the ball's kind of motion changes."""
    if state == const.sliding:
        return utils.get_slide_time(rvw, w.R, w.u_s, w.g)
    if state == const.rolling:
        return utils.get_roll_time(rvw, w.u_r, w.g)
    if state == const.spinning:
        return utils.get_spin_time(rvw, w.R, w.u_sp, w.g)
    if state == const.airborne:
        # Negative when a knock has already pushed the ball into the cloth.
        return max(utils.get_airborne_time(rvw, w.R, w.g), 0.0)
    return np.inf


@njit(cache=True)
def reach(rvw, w, seconds):
    """The furthest the ball can travel in that time."""
    speed = np.sqrt(rvw[1, 0] ** 2 + rvw[1, 1] ** 2)
    return speed * seconds + 0.5 * w.u_s * w.g * seconds**2 + 0.001


@njit(cache=True)
def near_segment(x, y, line, distance):
    dx, dy = line[3] - line[0], line[4] - line[1]
    share = ((x - line[0]) * dx + (y - line[1]) * dy) / (dx * dx + dy * dy)
    share = min(max(share, 0.0), 1.0)
    return np.hypot(x - line[0] - share * dx, y - line[1] - share * dy) <= distance


@njit(cache=True)
def _solve(C):
    if C[4] == 0.0:
        return np.array([*quadratic.solve(C[2], C[1], C[0])], dtype=np.complex128)
    return quartic.solve(C[4], C[3], C[2], C[1], C[0])


@njit(cache=True)
def resting_line_time(rvw, state, line, w):
    """A ball on the cloth meets a level cushion when its distance across the
    table from the cushion's line reaches a fixed value: a quadratic."""
    speed = np.hypot(rvw[1, 0], rvw[1, 1])
    if state == const.rolling:
        ax, ay = -w.u_r * w.g * rvw[1, 0] / speed, -w.u_r * w.g * rvw[1, 1] / speed
    else:
        ux = rvw[1, 0] - w.R * rvw[2, 1]
        uy = rvw[1, 1] + w.R * rvw[2, 0]
        slip = np.hypot(ux, uy)
        ax, ay = -w.u_s * w.g * ux / slip, -w.u_s * w.g * uy / slip
    dx, dy = line[3] - line[0], line[4] - line[1]
    length = np.hypot(dx, dy)
    dx, dy = dx / length, dy / length
    offset = (rvw[0, 1] - line[1]) * dx - (rvw[0, 0] - line[0]) * dy
    v = rvw[1, 1] * dx - rvw[1, 0] * dy
    a = 0.5 * (ay * dx - ax * dy)
    contact = np.sqrt((w.R + line[6]) ** 2 - (line[2] - w.R) ** 2)
    best = np.inf
    for side in (-contact, contact):
        for root in quadratic.solve(a, v, offset - side):
            t = root.real
            if not (0.0 < t < best) or abs(root.imag) > 1e-9:
                continue
            # Only count it when the ball is closing on the cushion.
            if (offset + v * t + a * t * t) * (v + 2 * a * t) >= 0.0:
                continue
            x = rvw[0, 0] + rvw[1, 0] * t + 0.5 * ax * t * t
            y = rvw[0, 1] + rvw[1, 1] * t + 0.5 * ay * t * t
            along = (x - line[0]) * dx + (y - line[1]) * dy
            if 0.0 < along < length:
                best = t
    return best


@njit(cache=True)
def line_time(rvw, state, line, w):
    if state != const.airborne:
        return resting_line_time(rvw, state, line, w)
    p = polynomial(state, rvw, w.R, w.u_r, w.u_s, w.g)
    start, end = line[0:3].copy(), line[3:6].copy()
    length = ptmath.norm3d(end - start)
    turn = ptmath.rotation_matrix_from_vector_to_vector((end - start) / length, np.array([0.0, 0.0, 1.0]))
    p = ptmath.rotate_vectors(turn, p)
    origin = ptmath.rotate_vector(turn, start)
    C = circle_quartic(p.T[0:2], origin[0:2], line[6] + w.R)
    return line_root(_solve(C), p, origin, length)


@njit(cache=True)
def ball_time(rvw1, state1, rvw2, state2, w):
    if not moving(state1) and not moving(state2):
        return np.inf
    if ptmath.norm3d(rvw1[0] - rvw2[0]) < 2 * w.R:
        return 0.0 if ptmath.is_approaching(rvw1, rvw2) else np.inf
    p12 = (polynomial(state1, rvw1, w.R, w.u_r, w.u_s, w.g)
           - polynomial(state2, rvw2, w.R, w.u_r, w.u_s, w.g))
    return approaching_root(_solve(sphere_quartic(p12.T, 2 * w.R)), p12)
