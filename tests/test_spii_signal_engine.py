import unittest
from spii_signal_engine import evaluate


def bar(i, o=100.0, h=100.2, l=99.8, c=100.0, v=10.0):
    return {"open": o, "high": h, "low": l, "close": c,
            "volume": v, "close_time_ms": i}


class SpiISignalEngineTests(unittest.TestCase):
    def test_one_output_per_input_bar(self):
        bars = [bar(i, c=100+i*0.01, o=100+i*0.01,
                    h=100.2+i*0.01, l=99.8+i*0.01) for i in range(260)]
        result = evaluate(bars, [None]*len(bars), use_mtf=False)
        self.assertEqual(len(result), len(bars))

    def test_missing_mtf_data_fails_closed(self):
        bars = [bar(i, c=100+i*0.01, o=100+i*0.01,
                    h=100.2+i*0.01, l=99.8+i*0.01) for i in range(300)]
        result = evaluate(bars, [None]*len(bars), use_mtf=True)
        self.assertFalse(any(x["buy"] or x["sell"] for x in result))

    def test_flat_market_has_no_primary_entries(self):
        bars = [bar(i) for i in range(300)]
        result = evaluate(bars, [(0, 0, 0)]*len(bars), use_mtf=True)
        self.assertFalse(any(x["buy"] or x["sell"] for x in result))

    def test_invalid_mtf_length_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate([bar(0)]*30, [], use_mtf=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
