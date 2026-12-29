import unittest

from sim.shot import play
from sim.table import RADIUS, layout

# Both balls on the long centre line, red ahead of the white.
STRAIGHT = {"white": [0.889, 1.0], "red": [0.889, 1.6], "aim": 90, "power": 0.25,
            "side": 0, "top": 0, "elevation": 0}


def final(result, ball="white"):
    return result["balls"][ball][-1][:3]


class ShotTest(unittest.TestCase):
    def test_straight_shot_moves_the_red_forward(self):
        self.assertGreater(final(play(**STRAIGHT), "red")[1], 1.6)

    def test_screw_stun_and_follow(self):
        shot = {**STRAIGHT, "power": 0.4}
        screw, plain, follow = (play(**{**shot, "top": top})["balls"]["white"]
                                for top in (-0.45, 0, 0.45))
        contact = 1.6 - 2 * RADIUS
        self.assertLess(min(f[1] for f in screw[60:]), contact - 0.3)
        self.assertGreater(max(f[1] for f in follow), max(f[1] for f in plain))

    def test_right_side_spins_anticlockwise_from_above(self):
        result = play(**{**STRAIGHT, "side": 0.3})
        self.assertGreater(result["balls"]["white"][2][5], 0)

    def test_raised_cue_makes_the_white_jump(self):
        result = play(**{**STRAIGHT, "power": 0.7, "elevation": 45})
        self.assertGreater(max(f[2] for f in result["balls"]["white"]), 3 * RADIUS)

    def test_same_shot_gives_same_result(self):
        self.assertEqual(play(**STRAIGHT), play(**STRAIGHT))

    def test_rejects_bad_shots(self):
        for change in ({"power": 5}, {"white": [-1, 0]}, {"red": [0.889, 1.0]},
                       {"aim": float("nan")}, {"side": 0.5, "top": 0.5},
                       {"elevation": 90}):
            with self.assertRaises(ValueError, msg=change):
                play(**{**STRAIGHT, **change})

    def test_table_is_full_size(self):
        table = layout()
        self.assertAlmostEqual(table["length"], 3.569, places=3)
        self.assertEqual(len(table["pockets"]), 6)


if __name__ == "__main__":
    unittest.main()
