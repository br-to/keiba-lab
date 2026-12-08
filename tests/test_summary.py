import unittest
from summary import summarize


def row(mode="actual", status="settled", **kwargs):
    return dict(race_id="test", mode=mode, status=status, **kwargs)


class SummaryTests(unittest.TestCase):
    def test_unverified_is_not_a_loss(self):
        actual = summarize([row(status="unverified")])["actual"]
        self.assertIsNone(actual["net_yen"])
        self.assertEqual(actual["unverified"], 1)

    def test_paper_separate_and_refund_counted(self):
        amounts = dict(stake_yen=500, payout_yen=600, refund_yen=100)
        totals = summarize([row(**amounts), row(mode="paper", status="pass")])
        self.assertEqual(totals["actual"]["net_yen"], 200)
        self.assertEqual(totals["actual"]["return_pct"], 140)
        self.assertIsNone(totals["paper:candidate"]["return_pct"])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            summarize([row(status="pass"), row(status="unverified")])

    def test_unknown_amounts_not_settled(self):
        with self.assertRaises(ValueError):
            summarize([row(stake_yen=100, payout_yen=None, refund_yen=0)])

    def test_same_race_can_have_two_paper_strategies(self):
        amounts = dict(stake_yen=500, payout_yen=0, refund_yen=0)
        totals = summarize([row(mode="paper", strategy="baseline", **amounts), row(mode="paper", status="pass")])
        self.assertEqual(totals["paper:baseline"]["max_drawdown_yen"], 500)
        self.assertEqual(totals["paper:candidate"]["passed"], 1)
