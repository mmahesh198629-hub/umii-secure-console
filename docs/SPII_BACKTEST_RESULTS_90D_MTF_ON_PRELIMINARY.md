# SPII Default MTF-ON Backtest — Preliminary Reference-Mirror Result

Status: **PRELIMINARY / NOT ACCEPTED AS A TRADINGVIEW-VERIFIED STRATEGY RESULT**

Branch: `experiment/spii-supertrend-utbot`  
Source indicator: `tradingview/SPII_MASTER_v2_0_Quality_Intelligence_Chart.pine`  
Reference engine: `tests/spii_backtest_engine.py` + `tests/spii_signal_engine.py`  
Market: Binance BTCUSDT Spot OHLCV  
Chart/execution timeframe: 15 minutes  
MTF context: 1m + 5m + 15m, default enabled  
Filters: Supertrend OFF; UT-style ATR stop OFF; liquidity pools visual-only.

## 1. Data integrity

- Endpoint: Binance public market-data API `https://data-api.binance.vision/api/v3/klines`.
- 1m candles: 130,575.
- Aggregated 5m candles: 26,115.
- Aggregated 15m candles: 8,705.
- Coverage: 2026-10-03 00:00 UTC through 2027-01-01 16:15 UTC (last 15m candle close).
- Missing 1m intervals: 0.
- SHA-256 of canonical raw 1m API rows (JSON compact encoding): `77e1e7fb4d715b45ed4572ccc6b317b1ff10c907f022b6effbef5d0e725fd084`.

## 2. Signal and trade counts

- Reference-mirror signals: 133 (54 BUY, 79 SELL).
- Executed trades: 126 (53 long, 73 short).
- Invalid-risk skipped entries: 0.
- MTF bias per 15m decision close uses the latest fully closed 1m, 5m and 15m candle. The 15m bar is included only at its close.
- Entry: next 15m open after signal close.
- One position at a time; no pyramiding.
- No same-bar re-entry after a stop/target exit and no same-bar reversal after an opposite-signal exit.
- Initial stop: 1.5 × ATR(14) at signal close; target: 2R from actual entry.
- Stop-first if stop and target both touched in one 15m candle.
- Opposite signal exits at next 15m open.
- Final open trade closes at final sample close.

## 3. Preliminary results

| Round-trip cost | Trades | Wins | Losses | Win rate | Net compounded return | Profit factor | Max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5 bps | 126 | 41 | 85 | 32.54% | -2.30% | 0.9660 | 10.20% |
| 10 bps | 126 | 41 | 85 | 32.54% | -8.26% | 0.8539 | 13.03% |
| 20 bps | 126 | 41 | 85 | 32.54% | -19.13% | 0.6746 | 19.69% |

At 10 bps:
- Long: 53 trades, 16 wins, 30.19% win rate, compounded net return -4.63%.
- Short: 73 trades, 25 wins, 34.25% win rate, compounded net return -3.81%.
- Exit counts: 83 stop, 41 target, 1 opposite-signal next-open, 1 end-of-test.

## 4. Interpretation

This reference-mirror run is **not profitable** under the stated 1.5 ATR stop / 2R target and cost assumptions. The 95% win-rate objective is not met; measured result is 32.54% over 126 trades for this preliminary run. This is not a promise or forecast.

## 5. Important validation limitations

This result must not be represented as TradingView Strategy Tester output or as a TradingView-runtime-verified strategy result.

Still unresolved:
1. The independent Python signal engine has not been reconciled bar-by-bar against exported TradingView signal timestamps.
2. TradingView's `request.security()` lower-timeframe historical/realtime behavior and exchange-feed differences have not been proven identical to this Binance-derived mapping.
3. Pine built-in `ta.dmi()`, `ta.atr()`, pivot tie-handling and all source state transitions have not been numerically reconciled against TradingView runtime.
4. First-60-day versus final-30-day split metrics have not yet been produced.
5. The full trade ledger has not yet been stored as a reproducible artifact.
6. Pine compile/replay and paper-forward validation remain pending.

The repository's deterministic SPII research tests currently pass **22/22**. These tests validate reference primitives and selected logic fixtures; they do not prove Pine parity.

## 6. Decision

**FAIL / DO NOT ACCEPT AS A PROFITABLE STRATEGY.** Keep this as a preliminary diagnostic result only. Do not change the Pine source or the existing UMII EMA 9/21 + ATR Paper Bot based on this run. Do not promote to live trading. Further validation and strategy redesign require a separately approved, evidence-based experiment.
