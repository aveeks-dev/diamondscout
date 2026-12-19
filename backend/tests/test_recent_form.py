import unittest

from app.core.scoring import recent_form_score


class RecentFormTests(unittest.TestCase):
    def test_uses_raw_counts_and_baseball_innings(self):
        # 6 2/3 plus 1 1/3 is eight innings. Season-to-date ERA and
        # WHIP are intentionally unrelated to the two game lines.
        games = [
            {"stat": {"outs": 20, "inningsPitched": "6.2", "earnedRuns": 1,
                      "hits": 5, "baseOnBalls": 1, "strikeOuts": 8,
                      "era": "3.99", "whip": "1.50"}},
            {"stat": {"inningsPitched": "1.1", "earnedRuns": 3,
                      "hits": 4, "baseOnBalls": 2, "strikeOuts": 1,
                      "era": "4.22", "whip": "1.65"}},
        ]
        _, breakdown = recent_form_score(games)
        self.assertEqual(breakdown, {
            "starts_used": 2, "last_era": 4.5, "last_whip": 1.5, "last_k9": 10.1,
        })

    def test_zero_out_start_penalizes_combined_rates(self):
        _, breakdown = recent_form_score([
            {"outs": 18, "earnedRuns": 0, "hits": 3, "baseOnBalls": 0, "strikeOuts": 5},
            {"outs": 0, "earnedRuns": 2, "hits": 2, "baseOnBalls": 1, "strikeOuts": 0},
        ])
        self.assertEqual(breakdown["starts_used"], 2)
        self.assertEqual(breakdown["last_era"], 3.0)
        self.assertEqual(breakdown["last_whip"], 1.0)

    def test_unusable_lines_leave_the_component_neutral(self):
        self.assertEqual(recent_form_score([]), (50.0, {"starts_used": 0}))
        self.assertEqual(
            recent_form_score([{"inningsPitched": "6.3", "earnedRuns": 1}]),
            (50.0, {"starts_used": 0}),
        )
