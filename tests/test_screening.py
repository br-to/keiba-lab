import unittest

from screening import screen


class ScreeningTests(unittest.TestCase):
    odds = {"1": 2.2, "2": 4.5, "3": 6, "4": 8, "5": 12, "6": 20, "7": 30, "8": 40}

    def test_mass_and_nonzero_excluded(self):
        result = screen(self.odds, ["1"], .30)
        adjusted = [h["adjusted"] for h in result["runners"].values()]
        self.assertAlmostEqual(sum(p["win"] for p in adjusted), 1)
        self.assertAlmostEqual(sum(p["top3"] for p in adjusted), 3)
        self.assertAlmostEqual(result["runners"]["1"]["adjusted"]["top3"], .70)
        self.assertGreater(result["runners"]["1"]["adjusted"]["win"], 0)

    def test_market_q_does_not_change_probabilities(self):
        base_q = screen(self.odds, ["1"], .30)["market_model_q"]
        for runner in screen(self.odds, ["1"], base_q)["runners"].values():
            for key in ("win", "top3"):
                self.assertAlmostEqual(runner["market"][key], runner["adjusted"][key])

    def test_all_excluded_cannot_place_when_q_is_one(self):
        result = screen(self.odds, ["1", "8"], 1)
        for horse in ("1", "8"):
            self.assertEqual(result["runners"][horse]["adjusted"]["top3"], 0)

    def test_invalid_inputs(self):
        for excluded, q in [([], .2), (["9"], .2), (["1"], 1.1), (list(self.odds)[:6], .2)]:
            with self.assertRaises(ValueError):
                screen(self.odds, excluded, q)
