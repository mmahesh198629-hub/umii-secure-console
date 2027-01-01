"""Deterministic unit tests for SPII liquidity-pool ranking semantics.

This mirrors the bounded pivot-cluster selection rules in the Pine source.
It does not compile Pine or constitute a BTC historical strategy backtest.
"""
from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class Pivot:
    price: float
    origin_bar: int


def rank_pool(pivots, close, current_bar, lookback, tolerance, min_touches):
    eligible = [
        p for p in pivots
        if current_bar - p.origin_bar <= lookback
    ]
    ranked = []
    for candidate in eligible:
        if candidate.price <= close:
            continue
        touches = sum(
            1 for other in eligible
            if abs(other.price - candidate.price) <= tolerance
        )
        if touches >= min_touches:
            ranked.append((touches, candidate.price - close, candidate.price))
    if not ranked:
        return None, 0
    # Match Pine: most touches first, then nearest candidate price.
    touches, _, price = min(ranked, key=lambda x: (-x[0], x[1]))
    return price, touches


def rank_low_pool(pivots, close, current_bar, lookback, tolerance, min_touches):
    eligible = [p for p in pivots if current_bar - p.origin_bar <= lookback]
    ranked = []
    for candidate in eligible:
        if candidate.price >= close:
            continue
        touches = sum(
            1 for other in eligible
            if abs(other.price - candidate.price) <= tolerance
        )
        if touches >= min_touches:
            ranked.append((touches, close - candidate.price, candidate.price))
    if not ranked:
        return None, 0
    touches, _, price = min(ranked, key=lambda x: (-x[0], x[1]))
    return price, touches


class LiquidityPoolRankingTests(unittest.TestCase):
    def test_equal_high_cluster_ranked(self):
        pivots = [Pivot(100.00, 90), Pivot(100.12, 95), Pivot(100.18, 99)]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 240, 0.25, 2), (100.0, 3))

    def test_equal_low_cluster_ranked(self):
        pivots = [Pivot(95.00, 90), Pivot(95.10, 95), Pivot(95.18, 99)]
        self.assertEqual(rank_low_pool(pivots, 96.0, 100, 240, 0.25, 2), (95.18, 3))

    def test_expired_pivots_do_not_count(self):
        pivots = [Pivot(100.0, 10), Pivot(100.1, 80)]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 30, 0.25, 2), (None, 0))

    def test_pivots_on_wrong_side_are_not_selected(self):
        pivots = [Pivot(98.0, 90), Pivot(98.1, 95)]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 240, 0.25, 2), (None, 0))

    def test_single_touch_does_not_qualify(self):
        pivots = [Pivot(100.0, 99)]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 240, 0.25, 2), (None, 0))

    def test_more_touches_outrank_nearer_smaller_cluster(self):
        pivots = [
            Pivot(100.0, 90), Pivot(100.1, 92), Pivot(100.2, 94),
            Pivot(99.4, 96), Pivot(99.5, 98),
        ]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 240, 0.25, 2), (100.0, 3))

    def test_nearest_candidate_wins_touch_count_tie(self):
        pivots = [
            Pivot(100.0, 90), Pivot(100.1, 92),
            Pivot(99.4, 96), Pivot(99.5, 98),
        ]
        self.assertEqual(rank_pool(pivots, 99.0, 100, 240, 0.25, 2), (99.4, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
