import random
import unittest
from math import atan2, degrees, hypot

from sim import motion
from sim.ball import Ball
from sim.shot import play
from sim.table import BALL_RADIUS as R
from sim.table import LENGTH, WIDTH


def shoot(balls, aim, power, side=0.0, top=0.0):
    motion.strike(balls[0], aim, power, side, top)
    return play(balls)


class ShotTest(unittest.TestCase):
    def test_straight_shot_moves_the_red_forward(self):
        balls = [Ball(0.5, 0.5), Ball(1.5, 0.5)]
        shot = shoot(balls, 0, 0.2)
        self.assertEqual(shot.hits[0], (0, 1))
        self.assertGreater(balls[1].x, 1.5)
        self.assertAlmostEqual(balls[1].y, 0.5, places=6)

    def test_backspin_brings_the_white_back(self):
        balls = [Ball(1.0, 0.5), Ball(1.4, 0.5)]
        shoot(balls, 0, 0.25, top=-0.5)
        self.assertLess(balls[0].x, 1.3)

    def test_cushion_sends_the_ball_back(self):
        balls = [Ball(1.0, 0.4)]
        shot = shoot(balls, 90, 0.3)
        self.assertGreaterEqual(len(shot.cushions), 1)
        self.assertAlmostEqual(balls[0].x, 1.0, places=6)

    def test_side_spin_changes_the_rebound(self):
        plain, spun = [Ball(1.0, 0.4)], [Ball(1.0, 0.4)]
        shoot(plain, 90, 0.3)
        shoot(spun, 90, 0.3, side=0.4)
        self.assertNotAlmostEqual(plain[0].x, spun[0].x, places=2)

    def test_pots_into_corner_and_middle_pockets(self):
        for x, y, target in ((0.5, 0.5, (0, 0)), (LENGTH / 2, 0.5, (LENGTH / 2, 0))):
            balls = [Ball(x, y)]
            shoot(balls, degrees(atan2(target[1] - y, target[0] - x)), 0.3)
            self.assertTrue(balls[0].potted, target)

    def test_ball_along_the_cushion_is_potted(self):
        balls = [Ball(0.8, R + 1e-6)]
        shoot(balls, 180, 0.3)
        self.assertTrue(balls[0].potted)

    def test_same_shot_gives_same_result(self):
        first, second = ([Ball(0.7, 0.7), Ball(2.2, 0.9)] for _ in range(2))
        shoot(first, 8.123, 0.8, 0.2, 0.3)
        shoot(second, 8.123, 0.8, 0.2, 0.3)
        self.assertEqual(first, second)

    def test_random_shots_stay_on_the_table(self):
        random.seed(1)
        for _ in range(500):
            balls = [Ball(0.7, 0.7), Ball(2.2, 0.9)]
            shot = shoot(balls, random.uniform(0, 360), random.uniform(0.05, 1),
                         random.uniform(-0.3, 0.3), random.uniform(-0.4, 0.4))
            self.assertLess(shot.duration, 120)
            live = [b for b in balls if not b.potted]
            for ball in live:
                self.assertTrue(R - 0.03 < ball.x < LENGTH - R + 0.03, ball)
                self.assertTrue(R - 0.03 < ball.y < WIDTH - R + 0.03, ball)
            if len(live) == 2:
                self.assertGreater(hypot(live[0].x - live[1].x,
                                         live[0].y - live[1].y), 2 * R - 1e-4)


if __name__ == "__main__":
    unittest.main()
