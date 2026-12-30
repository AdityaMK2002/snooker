import unittest

import numpy as np

from engine import compare, play, setup
from search import grid, rank
from search.find import find_shots

WHITE, RED = (0.6, 0.8), (0.9, 2.2)


class EngineTest(unittest.TestCase):
    def test_agrees_with_pooltool(self):
        agreement = compare.compare(200)
        self.assertGreater(agreement["hit"], 0.99)
        self.assertGreater(agreement["red potted"], 0.98)
        self.assertGreater(agreement["white potted"], 0.98)

    def test_no_shot_is_lost(self):
        shots = next(grid.coarse_batches(0.5))[:20000]
        strikes = setup.strikes(grid.SPINS, grid.POWERS)
        results = play.play_many(np.array(WHITE), np.array(RED), strikes, shots, setup.world())
        self.assertFalse(np.isnan(results).any())
        # A lost shot would be left with both balls in the corner.
        self.assertFalse(((results[:, play.WHITE_X] == 0) & (results[:, play.WHITE_Y] == 0)).any())


class SearchTest(unittest.TestCase):
    def test_good_means_red_in_and_white_out(self):
        results = np.zeros((3, play.COLUMNS))
        results[0, play.RED_POTTED] = 1
        results[1, [play.RED_POTTED, play.WHITE_POTTED]] = 1
        self.assertEqual(list(rank.is_good(results)), [True, False, False])

    def test_zoom_wraps_round_the_circle(self):
        angles = grid.around(np.array([[0.0, 1, 2]]), 0.002)[:, 0]
        np.testing.assert_allclose(angles, [359.998, 359.999, 0.0, 0.001, 0.002])

    def test_routes_are_ordered_simplest_first(self):
        results = np.zeros((3, play.COLUMNS))
        results[:, play.HIT] = [2, 1, 1]
        results[1, play.RED_CUSHIONS] = 2
        found, which = rank.routes(results, setup.world().pockets)
        self.assertEqual([tuple(found[i][:2]) for i in which], [(1, 0), (0, 2), (0, 0)])
        self.assertEqual(list(which), [2, 1, 0])

    def test_straight_pots_come_first(self):
        found = find_shots((0.75, 0.75), (0.95, 2.3), step=0.05)
        first = [(s["pocket"], s["cushions"]) for s in found["shots"][:2]]
        self.assertCountEqual(first, [("top left", 0), ("top right", 0)])
        counts = [s["cushions"] for s in found["shots"]]
        routes = {(s["pocket"], s["cushions"]) for s in found["shots"]}
        self.assertEqual(len(routes), len(counts))
        self.assertEqual(len(found["fan"]), 720)


if __name__ == "__main__":
    unittest.main()
