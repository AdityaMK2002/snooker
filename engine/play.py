"""Play many shots at once, on every core, keeping only how each one ended."""
import numpy as np
import pooltool.constants as const
from numba import njit, prange
from pooltool.physics import utils
from pooltool.physics.evolve import evolve_ball_motion

from engine import detect, resolve

MAX_EVENTS = 300
# Columns of a result row.
# HIT counts ball contacts; more than one means the white kissed the red again.
HIT, RED_POTTED, WHITE_POTTED, CUSHIONS_FIRST, WHITE_X, WHITE_Y, RED_X, RED_Y, RED_CUSHIONS = range(9)
COLUMNS = 9
NOTHING, CHANGE, BALLS, LINE, ARC, POCKET = range(6)


@njit(cache=True)
def _next_event(rvw, state, w):
    best, kind, who, what = np.inf, NOTHING, 0, 0
    for i in range(2):
        dt = detect.change_time(rvw[i], state[i], w)
        if dt < best:
            best, kind, who = dt, CHANGE, i
    if state[0] != const.pocketed and state[1] != const.pocketed:
        gap = np.hypot(rvw[0, 0, 0] - rvw[1, 0, 0], rvw[0, 0, 1] - rvw[1, 0, 1])
        if gap <= 2 * w.R + detect.reach(rvw[0], w, best) + detect.reach(rvw[1], w, best):
            dt = detect.ball_time(rvw[0], state[0], rvw[1], state[1], w)
            if dt < best:
                best, kind = dt, BALLS
    for i in range(2):
        if not detect.moving(state[i]):
            continue
        x, y = rvw[i, 0, 0], rvw[i, 0, 1]
        for j in range(len(w.lines)):
            line = w.lines[j]
            if detect.near_segment(x, y, line, detect.reach(rvw[i], w, best) + w.R + line[6]):
                dt = detect.line_time(rvw[i], state[i], line, w)
                if dt < best:
                    best, kind, who, what = dt, LINE, i, j
        for j in range(len(w.arcs)):
            a, b, height, r, nose, start, span = w.arcs[j]
            if np.hypot(x - a, y - b) - r <= detect.reach(rvw[i], w, best) + w.R + nose:
                if state[i] == const.airborne:
                    dt = detect.flying_jaw_time(rvw[i, 0] - w.arcs[j, 0:3], rvw[i, 1], w.g, r,
                                                w.R + nose, start, span)
                else:
                    dt = detect.jaw_time(rvw[i], state[i], a, b, r,
                                         w.u_s if state[i] == const.sliding else w.u_r,
                                         w.m, w.g, w.R, nose, height)
                if dt < best:
                    best, kind, who, what = dt, ARC, i, j
        for j in range(len(w.pockets)):
            a, b, r = w.pockets[j]
            if np.hypot(x - a, y - b) - r <= detect.reach(rvw[i], w, best):
                dt = detect.pocket_time(rvw[i], state[i], a, b, r, w.u_s if state[i] == const.sliding else w.u_r,
                                        w.m, w.g, w.R)
                if dt < best:
                    best, kind, who, what = dt, POCKET, i, j
    return best, kind, who, what


@njit(cache=True)
def _changed(rvw, state, w):
    """The state a ball moves into when its current motion runs out."""
    if state == const.sliding:
        return const.rolling
    if state == const.rolling:
        rvw[1] = 0.0
        rvw[2, 0] = rvw[2, 1] = 0.0
        return const.spinning
    if state == const.spinning:
        rvw[1:3] = 0.0
        return const.stationary
    resolve.onto_table(rvw, w)
    return utils.final_ball_motion_state(rvw, w.R)


@njit(cache=True)
def play_one(white, red, velocity, spin, w, out):
    rvw = np.zeros((2, 3, 3))
    state = np.zeros(2, dtype=np.int64)
    for i, (x, y) in enumerate((white, red)):
        rvw[i, 0, 0], rvw[i, 0, 1], rvw[i, 0, 2] = x, y, w.R
    rvw[0, 1], rvw[0, 2] = velocity, spin
    state[0] = utils.final_ball_motion_state(rvw[0], w.R)
    state[1] = const.stationary
    out[:] = 0.0

    for _ in range(MAX_EVENTS):
        dt, kind, who, what = _next_event(rvw, state, w)
        if kind == NOTHING:
            break
        for i in range(2):
            if state[i] != const.stationary and state[i] != const.pocketed:
                after, _ = evolve_ball_motion(state[i], rvw[i], w.R, w.m, w.u_s, w.u_sp, w.u_r, w.g, dt)
                rvw[i] = after
        if kind == CHANGE:
            state[who] = _changed(rvw[who], state[who], w)
        elif kind == BALLS:
            out[HIT] += 1
            resolve.between_balls(rvw[0], rvw[1], w)
            for i in range(2):
                state[i] = utils.final_ball_motion_state(rvw[i], w.R)
        elif kind == POCKET:
            state[who] = const.pocketed
            out[RED_POTTED if who == 1 else WHITE_POTTED] = 1
            rvw[who, 0, 0], rvw[who, 0, 1] = w.pockets[what, 0], w.pockets[what, 1]
            rvw[who, 1:3] = 0.0
        else:
            if kind == LINE:
                resolve.line_bounce(rvw[who], w.lines[what], w)
            else:
                resolve.arc_bounce(rvw[who], w.arcs[what], w)
            state[who] = utils.final_ball_motion_state(rvw[who], w.R)
            if who == 0 and out[HIT] == 0:
                out[CUSHIONS_FIRST] += 1
            elif who == 1:
                out[RED_CUSHIONS] += 1
    out[WHITE_X], out[WHITE_Y] = rvw[0, 0, 0], rvw[0, 0, 1]
    out[RED_X], out[RED_Y] = rvw[1, 0, 0], rvw[1, 0, 1]


@njit(cache=True)
def _play_or_fail(white, red, strike, w):
    """A row of NaN marks a failed shot. Without this one failing shot
    silently drops its whole block, and `try` cannot sit inside the loop."""
    out = np.empty(COLUMNS)
    try:
        play_one(white, red, strike[0], strike[1], w, out)
    except Exception:
        out[:] = np.nan
    return out


@njit(parallel=True, cache=True)
def play_many(white, red, strikes, shots, w):
    """shots rows are (aim in degrees, spin number, power number)."""
    results = np.empty((len(shots), COLUMNS), dtype=np.float32)
    for n in prange(len(shots)):
        angle = shots[n, 0] * np.pi / 180
        cos, sin = np.cos(angle), np.sin(angle)
        base = strikes[int(shots[n, 1]), int(shots[n, 2])]
        turned = np.empty((2, 3))
        for k in range(2):
            turned[k, 0] = cos * base[k, 0] - sin * base[k, 1]
            turned[k, 1] = sin * base[k, 0] + cos * base[k, 1]
            turned[k, 2] = base[k, 2]
        results[n] = _play_or_fail(white, red, turned, w)
    return results
