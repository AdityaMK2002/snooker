"""Turn pooltool's table, ball and cue into plain arrays for the fast engine."""
from typing import NamedTuple

import numpy as np
import pooltool as pt
from pooltool.physics.resolve.resolver import default_resolver

from sim.shot import MAX_CUE_SPEED, build
from sim.table import BALL_PARAMS, TABLE


class World(NamedTuple):
    R: float
    m: float
    u_s: float
    u_sp: float
    u_r: float
    g: float
    e_b: float
    f_c: float
    e_c: float
    e_t: float
    omega_ratio: float
    friction_a: float
    friction_b: float
    friction_c: float
    lines: np.ndarray    # p1, p2, nose radius
    arcs: np.ndarray     # centre x, y, z, radius, nose radius, arc start, arc span
    pockets: np.ndarray  # x, y, radius


def world():
    resolver = default_resolver()
    friction = resolver.ball_ball.friction
    segments = TABLE.cushion_segments
    p = BALL_PARAMS
    return World(
        p.R, p.m, p.u_s, p.u_sp, p.u_r, p.g, p.e_b, p.f_c, p.e_c, p.e_t,
        resolver.ball_linear_cushion.omega_ratio,
        friction.a, friction.b, friction.c,
        np.array([[*c.p1, *c.p2, c.nose_radius] for c in segments.linear.values()]),
        np.array([[*c.center, c.radius, c.nose_radius, c.arc_start, c.arc_span]
                  for c in segments.circular.values()]),
        np.array([[p.center[0], p.center[1], p.radius] for p in TABLE.pockets.values()]),
    )


def strikes(spins, powers):
    """Velocity and spin of the white for a shot along phi = 0.

    Indexed [spin, power, 0 velocity or 1 spin, axis]. Other directions are
    these turned about the vertical axis.
    """
    model = default_resolver().stick_ball
    out = np.empty((len(spins), len(powers), 2, 3))
    for i, (side, top) in enumerate(spins):
        for j, power in enumerate(powers):
            system = build((0.5, 0.5), (1.0, 2.0), 0.0, power, side, top)
            ball = system.balls["white"].copy()
            model.solve(system.cue, ball)
            out[i, j] = ball.state.rvw[1:3]
    return out
