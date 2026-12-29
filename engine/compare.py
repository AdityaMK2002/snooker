"""How often does the fast engine agree with pooltool on random shots?"""
import sys
import time

import numpy as np
import pooltool as pt

from engine import play, setup
from sim.shot import build

SPINS = ((0.0, 0.0), (0.0, 0.35), (0.0, -0.35), (0.35, 0.0), (-0.25, 0.25))
POWERS = tuple(np.linspace(0.05, 1.0, 20))
WHITE, RED = (0.6, 0.8), (0.9, 2.2)


def referee(shot):
    aim, spin, power = shot
    side, top = SPINS[int(spin)]
    system = build(WHITE, RED, aim, POWERS[int(power)], side, top)
    pt.simulate(system, inplace=True)
    white, red = system.balls["white"], system.balls["red"]
    return (red.state.s == pt.constants.pocketed, white.state.s == pt.constants.pocketed,
            any(e.event_type == pt.EventType.BALL_BALL for e in system.events),
            white.state.rvw[0, :2], red.state.rvw[0, :2])


def compare(count, seed=1):
    random = np.random.default_rng(seed)
    shots = np.column_stack([random.uniform(0, 360, count), random.integers(0, len(SPINS), count),
                             random.integers(0, len(POWERS), count)]).astype(float)
    # Half of them aimed at the red, so that hits and pots are well covered.
    towards = np.degrees(np.arctan2(RED[1] - WHITE[1], RED[0] - WHITE[0]))
    shots[::2, 0] = towards + random.uniform(-2, 2, len(shots[::2]))
    fast = play.play_many(np.array(WHITE), np.array(RED), setup.strikes(SPINS, POWERS), shots, setup.world())
    same = np.zeros(3)
    close = 0
    for shot, row in zip(shots, fast):
        red_in, white_in, hit, white, red = referee(shot)
        same += [hit == bool(row[play.HIT]), red_in == bool(row[play.RED_POTTED]),
                 white_in == bool(row[play.WHITE_POTTED])]
        close += (white_in or np.linalg.norm(white - row[[play.WHITE_X, play.WHITE_Y]]) < 0.01) and (
            red_in or np.linalg.norm(red - row[[play.RED_X, play.RED_Y]]) < 0.01)
    return dict(zip(("hit", "red potted", "white potted"), same / count), within_1cm=close / count)


if __name__ == "__main__":
    start = time.perf_counter()
    print(compare(int(sys.argv[1]) if len(sys.argv) > 1 else 3000))
    print(f"{time.perf_counter() - start:.0f} s")
