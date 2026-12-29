import unittest

from viewer.server import run_shot

REQUEST = {"white": [0.7, 0.7], "red": [2.2, 0.9], "aim": 8, "power": 0.4,
           "side": 0, "top": 0}


class RunShotTest(unittest.TestCase):
    def test_returns_frames(self):
        result = run_shot(REQUEST)
        self.assertGreater(result["duration"], 0)
        self.assertGreater(len(result["frames"]), 1)

    def test_rejects_bad_requests(self):
        for change in ({"power": 5}, {"white": [-1, 0]}, {"red": [0.7, 0.7]},
                       {"aim": float("nan")}, {"side": 0.5, "top": 0.5}):
            with self.assertRaises(ValueError, msg=change):
                run_shot({**REQUEST, **change})


if __name__ == "__main__":
    unittest.main()
