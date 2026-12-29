"""pooltool's Stronge cushion solver without its logging, which cannot compile.

Adapted from pooltool 1.0.1 (Apache-2.0),
physics/resolve/stronge_compliant.py.
"""
import math

from numba import njit
from pooltool.physics.resolve import stronge_compliant as s


def _compiled(name):
    function = getattr(s, name)
    return function if hasattr(function, "py_func") else njit(cache=True)(function)


frequency_n = _compiled("frequency_n")
frequency_t = _compiled("frequency_t")
compression_duration = _compiled("compression_duration")
collision_duration = _compiled("collision_duration")
is_gross_slip = _compiled("is_gross_slip")
is_initial_stick = _compiled("is_initial_stick")
stick_time_for_initial_slip = _compiled("stick_time_for_initial_slip")
u_t_initial_slip = _compiled("u_t_initial_slip")
v_t_initial_slip = _compiled("v_t_initial_slip")
v_t_stick = _compiled("v_t_stick")
t_c_shift = _compiled("t_c_shift")
phase_angle_restitution = _compiled("phase_angle_restitution")
v_n_restitution = _compiled("v_n_restitution")


@njit(cache=True)
def close(a, b):
    return abs(a - b) <= 1e-8 + 1e-5 * abs(b)


# pooltool finds these two times with scipy, so they are found by halving here.
HALVINGS = 55


@njit(cache=True)
def _initial_stick_gap(t, slant, omega_t, omega_n, mu, e_n, eta_squared):
    return abs(-slant * math.sin(omega_t * t)) - (
        mu * eta_squared * omega_t / omega_n * math.sin(phase_angle_restitution(t, omega_n, e_n)))


@njit(cache=True)
def slip_time_for_initial_stick(slant, omega_t, omega_n, mu, e_n, eta_squared, t_c, t_f):
    if close(slant, 0.0):
        return t_f
    if close(slant, mu * eta_squared):
        return t_c
    low, high = t_c, t_f
    positive = _initial_stick_gap(low, slant, omega_t, omega_n, mu, e_n, eta_squared) > 0
    for _ in range(HALVINGS):
        middle = (low + high) / 2
        if (_initial_stick_gap(middle, slant, omega_t, omega_n, mu, e_n, eta_squared) > 0) == positive:
            low = middle
        else:
            high = middle
    return low


@njit(cache=True)
def _stick_gap(t, v_n_0, omega_t, omega_n, mu, e_n, eta_squared, t_stick, u_then, v_then):
    spring = (u_then * math.cos(omega_t * (t - t_stick))
              - v_then / omega_t * math.sin(omega_t * (t - t_stick)))
    return abs(omega_n / (mu * v_n_0) * spring) - eta_squared * math.sin(
        phase_angle_restitution(t, omega_n, e_n))


@njit(cache=True)
def slip_time_for_stick(v_t_0, v_n_0, ratio, omega_t, omega_n, mu, e_n, eta_squared, t_c, t_f,
                        t_stick, u_then, v_then):
    slant = v_t_0 / v_n_0
    if close(slant, mu * eta_squared):
        return t_c
    if close(slant, mu * ((1 + e_n) * ratio - eta_squared / e_n)):
        return t_f
    low, high = t_c, t_f
    args = (v_n_0, omega_t, omega_n, mu, e_n, eta_squared, t_stick, u_then, v_then)
    positive = _stick_gap(low, *args) > 0
    for _ in range(HALVINGS):
        middle = (low + high) / 2
        if (_stick_gap(middle, *args) > 0) == positive:
            low = middle
        else:
            high = middle
    return low


@njit(cache=True)
def stronge(v_t_0, v_n_0, m, beta_t, beta_n, mu, e_n, k_n, eta_squared):
    """Return the tangential and normal velocity after the collision."""
    ratio = beta_t / beta_n
    slant = v_t_0 / v_n_0
    omega_n = frequency_n(beta_n, k_n, m)
    omega_t = frequency_t(omega_n, ratio, eta_squared)
    t_c = compression_duration(omega_n)
    t_f = collision_duration(t_c, e_n)
    if is_gross_slip(slant, mu, e_n, eta_squared, ratio):
        v_t_f = v_t_0 - mu * v_n_0 * ratio * (1 + e_n)
    elif is_initial_stick(slant, mu, eta_squared):
        t_slip = slip_time_for_initial_stick(slant, omega_t, omega_n, mu, e_n, eta_squared, t_c, t_f)
        v_t_f = v_t_stick(t_slip, omega_t, v_t_0) + mu * v_n_0 * ratio * e_n * (
            1 + math.cos(omega_n * t_slip / e_n + t_c_shift(e_n)))
    else:
        t_stick = stick_time_for_initial_slip(slant, ratio, mu, e_n, eta_squared, t_c)
        u_then = u_t_initial_slip(t_stick, t_c, v_n_0, mu, eta_squared, omega_n, e_n)
        v_then = v_t_initial_slip(t_stick, t_c, v_t_0, v_n_0, mu, ratio, omega_n, e_n)
        t_slip = slip_time_for_stick(v_t_0, v_n_0, ratio, omega_t, omega_n, mu, e_n, eta_squared,
                                     t_c, t_f, t_stick, u_then, v_then)
        v_t_f = v_t_stick(t_slip, omega_t, v_then, u_then, t_stick) + ratio * mu * v_n_0 * e_n * (
            1 + math.cos(phase_angle_restitution(t_slip, omega_n, e_n)))
    return v_t_f, v_n_restitution(t_f, v_n_0, omega_n, e_n)
