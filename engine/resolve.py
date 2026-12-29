"""What happens at a collision, using pooltool's collision models."""
import numpy as np
import pooltool.ptmath as ptmath
from numba import njit
from pooltool.physics import utils
from pooltool.physics.resolve.ball_ball import frictional_inelastic
from pooltool.physics.resolve.ball_table import frictional_inelastic as table_model
from pooltool.physics.resolve.ball_table.core import bounce_height

from engine.cushion import stronge
from engine.detect import _compiled

balls_along_x = _compiled(frictional_inelastic._resolve_ball_ball_x_normal)
on_cloth = _compiled(table_model._resolve_ball_table)
landing_height = _compiled(bounce_height)
SPACER = 1e-6
MIN_BOUNCE = 0.005


@njit(cache=True)
def off_cushion(rvw, normal, w):
    """Stronge's compliant cushion, as pooltool applies it."""
    contact = utils.surface_velocity(rvw, -normal, w.R)
    v_n, v_t, tangent = ptmath.decompose_normal_tangent(contact, normal, True)
    beta_t, beta_n = 3.5, 1.0
    v_t_after, v_n_after = stronge(v_t, v_n, w.m, beta_t, beta_n, w.f_c, w.e_c, 1e3,
                                   (beta_t / beta_n) / w.omega_ratio**2)
    change_n = (v_n_after - v_n) / beta_n
    change_t = (v_t_after - v_t) / beta_t
    rvw[1] += change_n * normal + change_t * tangent
    rvw[2] += (2.5 / w.R) * ptmath.cross(-normal, change_t * tangent)


@njit(cache=True)
def nudge(rvw, shift, w):
    """Move a ball clear of a cushion without lifting it off, or into, the cloth."""
    resting = abs(rvw[0, 2] - w.R) < 1e-9 and rvw[1, 2] == 0.0
    rvw[0] += shift
    if resting:
        rvw[0, 2] = w.R


@njit(cache=True)
def line_bounce(rvw, line, w):
    start = line[0:3].copy()
    axis = ptmath.unit_vector(line[3:6] - start)
    out = rvw[0] - start
    out = out - np.dot(out, axis) * axis
    normal = ptmath.unit_vector(out)
    nudge(rvw, (w.R + line[6] + SPACER - ptmath.norm3d(out)) * normal, w)
    off_cushion(rvw, normal, w)


@njit(cache=True)
def arc_bounce(rvw, arc, w):
    centre = arc[0:3].copy()
    radial = rvw[0] - centre
    radial[2] = 0.0
    nose = centre + arc[3] * ptmath.unit_vector(radial)
    out = rvw[0] - nose
    normal = ptmath.unit_vector(out)
    nudge(rvw, (w.R + arc[4] + SPACER - ptmath.norm3d(out)) * normal, w)
    off_cushion(rvw, normal, w)


@njit(cache=True)
def between_balls(rvw1, rvw2, w):
    between = rvw2[0] - rvw1[0]
    distance = ptmath.norm3d(between)
    unit = between / distance
    rvw1[0] -= (2 * w.R + SPACER - distance) / 2 * unit
    rvw2[0] += (2 * w.R + SPACER - distance) / 2 * unit
    slide = (utils.tangent_surface_velocity(rvw1, unit, w.R)
             - utils.tangent_surface_velocity(rvw2, -unit, w.R))
    friction = w.friction_a + w.friction_b * np.exp(-w.friction_c * ptmath.norm3d(slide))
    turn = ptmath.rotation_matrix_from_vector_to_vector(rvw2[0] - rvw1[0], np.array([1.0, 0.0, 0.0]))
    one = ptmath.rotate_vectors(turn, rvw1[1:3].copy())
    two = ptmath.rotate_vectors(turn, rvw2[1:3].copy())
    v1, w1, v2, w2 = balls_along_x(one[0].copy(), one[1].copy(), w.m, w.R,
                                   two[0].copy(), two[1].copy(), w.m, w.R, friction, w.e_b)
    for rvw, v, spin in ((rvw1, v1, w1), (rvw2, v2, w2)):
        pair = np.empty((2, 3))
        pair[0], pair[1] = v, spin
        rvw[1:3] = ptmath.rotate_vectors(turn.T.copy(), pair)


@njit(cache=True)
def onto_table(rvw, w):
    if rvw[1, 2] >= 0.0:
        rvw[0, 2], rvw[1, 2] = w.R, 0.0
        return
    after = on_cloth(rvw, w.R, w.u_s, w.e_t)
    if landing_height(after[1, 2], w.g) < MIN_BOUNCE:
        after[1, 2] = 0.0
    rvw[:] = after
    rvw[0, 2] = w.R
