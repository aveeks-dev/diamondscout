import unittest
from unittest.mock import AsyncMock

from app.data.mlb_client import MlbClient


class PitcherGameLogTests(unittest.IsolatedAsyncioTestCase):
    async def test_only_starts_ordered_newest_first_before_limit(self):
        games = [
            {"date": "2025-04-03", "stat": {"gamesStarted": 1}},
            {"date": "2025-04-15", "stat": {"gamesStarted": 0}},
            {"date": "2025-04-12", "stat": {"gamesStarted": 1}},
            {"date": "2025-04-09", "stat": {"gamesStarted": "1"}},
        ]
        client = MlbClient()
        self.addAsyncCleanup(client.aclose)
        client._get = AsyncMock(return_value={"stats": [{"splits": games}]})
        self.assertEqual(
            await client.pitcher_last_n_games(1, 2025, n=2),
            [games[2], games[3]],
        )
