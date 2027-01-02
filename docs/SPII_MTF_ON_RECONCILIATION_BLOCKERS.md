# SPII MTF-ON Validation — Reconciliation Blockers and Next Required Evidence

Status: **OPEN — NOT TradingView-runtime verified**

## Work completed

- Corrected the independent EMA reference to seed from the first source value and use the recursive EMA formula.
- Corrected the DMI reference warm-up logic in earlier commits.
- Ran all repository SPII research unit tests from the current branch: **22 passed, 0 failed**.
- Re-fetched Binance BTCUSDT Spot 1m data and aggregated causal 5m/15m candles for the 90-day test window.
- Verified 130,575 1m candles, 26,115 5m candles, 8,705 15m candles, and zero missing 1m intervals.
- Data window: 2026-10-03 00:00 UTC through 2027-01-01 16:15 UTC.
- Canonical raw 1m JSON SHA-256: `77e1e7fb4d715b45ed4572ccc6b317b1ff10c907f022b6effbef5d0e725fd084`.
- Re-ran the independent MTF-on reference mirror with the corrected EMA/DMI reference and causal latest-closed 1m/5m/15m mapping.
- Reconfirmed the 10 bps result reported in `SPII_BACKTEST_RESULTS_90D_MTF_ON_PRELIMINARY.md`: 126 trades, 41 wins, 85 losses, 32.54% win rate, -8.26% compounded net return, PF 0.8539, max DD 13.03%.

## Split-analysis discrepancy

A separate time-split/ledger extraction pass returned 81 first-60-day entries and 46 final-30-day entries (127 total), which does not reconcile with the 126-trade headline run. This discrepancy means the split figures and extracted ledger are **not accepted**. Do not use them as final evidence. Reproduce a single canonical trade ledger and derive every headline and split metric from that same ledger before publication.

## Why TradingView reconciliation is still open

The Python signal model is an independent reference mirror, not the TradingView Pine runtime. There is no authenticated TradingView chart export or Strategy Tester signal/trade export in this repository or connected session. Without TradingView's actual signal timestamps, bar-by-bar parity cannot be claimed.

Potential differences still requiring direct reconciliation:
1. Pine built-in `ta.dmi()` and `ta.atr()` numerical initialization and edge cases.
2. Pine `ta.pivothigh/ta.pivotlow` tie behavior.
3. `request.security()` lower-timeframe historical versus realtime values and feed alignment.
4. Trend state reset, cooldown, and signal/entry sequencing.
5. TradingView chart feed versus Binance public Spot API candles.

## Required external evidence

To close the parity check, obtain a TradingView export for BTCUSDT 15m over the same date window containing at minimum:
- signal timestamp (bar close time),
- signal side (BUY/SELL),
- ideally the indicator's MTF values (1m/5m/15m) and key diagnostic values.

A TradingView Strategy Tester export can additionally support execution reconciliation, but this Pine file is currently an `indicator()`, not a `strategy()`; its alerts or plotted signals must be exported separately unless a separately approved strategy wrapper is created.

## Safety decision

- Do not change the Pine source or existing EMA 9/21 + ATR Paper Bot based on the preliminary run.
- Do not call the preliminary result TradingView-verified.
- Do not promote to live trading.
- Task 1 remains **IN PROGRESS** until canonical ledger reproducibility and TradingView signal reconciliation are completed.
