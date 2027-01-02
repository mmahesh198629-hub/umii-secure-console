import unittest

from spii_backtest_engine import (
    Position, atr, confirmed_pivots, dmi_adx, ema, last_closed_htf_index,
    resolve_barrier, round_trip_net_return, rma,
)


def bar(o, h, l, c, t=0):
    return {"open": o, "high": h, "low": l, "close": c,
            "volume": 10.0, "close_time_ms": t}


class IndicatorPrimitiveTests(unittest.TestCase):
    def test_ema_matches_tradingview_first_value_seed(self):
        self.assertEqual(ema([1, 2, 3, 4], 3), [1.0, 1.5, 2.25, 3.125])

    def test_ema_is_available_from_first_bar(self):
        self.assertAlmostEqual(ema([10, 20], 200)[0], 10.0)
        self.assertAlmostEqual(ema([10, 20], 200)[1], 10.09950248756219, places=14)

    def test_rma_wilder_recurrence(self):
        self.assertEqual(rma([1, 2, 3, 4], 3), [None, None, 2.0, 8.0 / 3.0])

    def test_atr_true_range_uses_previous_close(self):
        bars = [bar(10, 12, 9, 11), bar(11, 15, 10, 14)]
        self.assertEqual(atr(bars, 1), [3.0, 5.0])

    def test_confirmed_pivot_not_available_before_right_bars(self):
        bars = [
            bar(5, 6, 4, 5), bar(5, 8, 4, 6), bar(6, 10, 5, 9),
            bar(9, 7, 6, 7), bar(7, 6, 3, 4),
        ]
        highs, lows = confirmed_pivots(bars, left=2, right=2)
        self.assertEqual(highs, [(4, 2, 10)])
        self.assertEqual(lows, [])

    def test_htf_mapping_uses_only_closed_candles(self):
        htf = [{"close_time_ms": 300}, {"close_time_ms": 600}]
        self.assertEqual(last_closed_htf_index(htf, 299), None)
        self.assertEqual(last_closed_htf_index(htf, 300), 0)
        self.assertEqual(last_closed_htf_index(htf, 599), 0)
        self.assertEqual(last_closed_htf_index(htf, 600), 1)

    def test_stop_wins_when_both_barriers_hit(self):
        p = Position("long", 0, 100, 95, 110)
        self.assertEqual(resolve_barrier(p, bar(100, 112, 94, 105)), (95, "stop"))

    def test_target_exit_when_stop_not_hit(self):
        p = Position("short", 0, 100, 105, 90)
        self.assertEqual(resolve_barrier(p, bar(100, 103, 88, 92)), (90, "target"))


    def test_dmi_first_valid_di_and_adx_match_pine_warmup(self):
        bars = [
            bar(100 + i, 102 + i, 99 + i, 101 + i, i)
            for i in range(40)
        ]
        plus, minus, adx = dmi_adx(bars, 14, 14)
        self.assertIsNone(plus[13])
        self.assertIsNotNone(plus[14])
        self.assertIsNone(adx[26])
        self.assertIsNotNone(adx[27])
        self.assertAlmostEqual(adx[27], 100.0, places=8)

    def test_dmi_first_bar_is_missing_not_zero_seed(self):
        bars = [
            bar(100 + i, 102 + i, 99 + i, 101 + i, i)
            for i in range(32)
        ]
        plus, minus, adx = dmi_adx(bars, 14, 14)
        self.assertIsNone(plus[0])
        self.assertIsNone(minus[0])
        self.assertIsNone(adx[0])

    def test_round_trip_cost_reduces_return(self):
        self.assertLess(round_trip_net_return(100, 110, "long", 10),
                        round_trip_net_return(100, 110, "long", 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
