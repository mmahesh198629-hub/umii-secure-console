# SPII v1.5 — Quality Trend and Risk Architecture

## Status
- TradingView Pine v1.5 chart-only prototype added.
- Static source checks passed (Pine v6 directive, balanced delimiters, separate BUY/SELL, continuation rules, compression warning, two-stage trap state, confirmed-bar guards, alert declarations).
- TradingView compiler, historical replay, out-of-sample, and live-chart validation are still pending.
- This is not a production release and does not establish profitability.

## Product requirements
1. Prefer fewer, higher-quality, potentially longer-duration trend setups over frequent labels.
2. Detect early BUY/SELL entry candles and continuation opportunities in established major trends.
3. Major downtrend continuation SELL must be explicitly supported and tested.
4. Show support/resistance from confirmed pivots and range structure.
5. Label a trap only after a meaningful boundary sweep/rejection followed by a second-leg confirmation within a bounded number of bars. A wick alone is not a trap.
6. Detect compression/sideways conditions early and warn that volatility expansion may follow; do not predict direction without evidence.
7. Keep chart labels sparse, distinct, and non-overlapping; use WAIT when evidence is insufficient.
8. All signals are hypotheses; no guaranteed prediction or profit claims.

## Pine prototype behavior
- Major trend: EMA 20/50/200 alignment, price location, DMI direction, ADX.
- Entry: confirmed range breakout or fast-EMA pullback rejection in major trend direction, with volume participation and cooldown.
- Trap hypothesis: range sweep plus wick and volume, then close beyond the sweep candle extreme within the confirmation window.
- Sideways warning: narrow Bollinger width, ATR below its moving average, and ADX below trend threshold.
- Support/resistance: confirmed 5/5 pivots.
- Limitation: Pine data is chart-derived only. It does not ingest UMII backend order-book, OI, funding, liquidation, or cross-exchange feeds.

## Backend intelligence work still required
1. Define a versioned, authenticated, read-only signal snapshot contract between UMII backend and chart/client display.
2. Build feature extraction from existing quality-gated data: multi-timeframe candles, order-book imbalance/depth changes, trade-flow delta, spread, liquidation events, OI/funding, cross-exchange divergence, and freshness/data-quality flags.
3. Build separate state machines for trend ignition, trend continuation, compression/expansion risk, support/resistance reaction, and two-stage trap confirmation.
4. Require independent evidence groups and freshness gates; missing/stale feeds must lower confidence or force WAIT, never silently substitute chart-only data.
5. Store every candidate, evidence features, decision, invalidation, and subsequent outcome for audit/backtest.
6. Backtest chronologically with no look-ahead, split train/validation/out-of-sample periods, include fees/slippage, measure precision, false positives, adverse excursion, favourable excursion, duration, and coverage.
7. Only promote rules after predefined acceptance thresholds are met. Do not tune on the final holdout.
8. Keep paper-only; do not place live orders.

## Acceptance tests
- Major downtrend: at least one eligible continuation SELL after a valid pullback/rejection, not only at initial trend transition.
- Major uptrend: symmetric continuation BUY test.
- Trap: wick-only sweep without second leg must not print TRAP; sweep + retest/second-leg confirmation may print once.
- Sideways: compression warning appears before expansion when the configured compression criteria are met; no direction prediction.
- Labels: no simultaneous contradictory BUY/SELL/trap labels on the same bar.
- Data quality: stale or missing backend features force WAIT and display the reason.
- Historical/out-of-sample: report results by regime and timeframe; no completion claim until reviewed.
