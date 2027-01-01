# SPII Full Strategy Backtest Protocol

Status: protocol specification only; no backtest results are claimed by this document.
Target branch: `experiment/spii-supertrend-utbot`
Source under test: `tradingview/SPII_MASTER_v2_0_Quality_Intelligence_Chart.pine`
Market/data baseline: Binance BTCUSDT Spot OHLCV; 15-minute execution chart.

## 1. Purpose and separation

Evaluate the existing SPII BUY/SELL signals as a standalone, reproducible strategy mirror. Do not modify the Pine indicator or the existing UMII EMA 9/21 + ATR Paper Bot. Keep liquidity-pool candidates as visual context only; they are not an entry vote in this test.

This is an independent reference backtest, not TradingView Strategy Tester output. Any mismatch between the mirror and Pine must be documented. Do not describe results as Pine-compiled or TradingView-verified.

## 2. Signal rules to mirror

Use the Pine source defaults unless a test explicitly declares a variant:
- Chart: 15m; EMA fast/middle/major = 20/50/200.
- DMI/ADX = 14/14; ADX floor 18.
- Volume ratio = current volume / SMA(volume, 20), floor 1.15.
- Breakout lookback = 20; entry cooldown = 12 chart bars.
- Confirmed pivots = 5 left / 5 right; near-level distance = 0.7 ATR.
- MTF enabled: 1m, 5m and 15m context; MTF EMA 20/50; require at least two aligned votes and no opposing 15m vote.
- Supertrend and UT-style filters are OFF by default.
- Use confirmed chart bars only. Preserve first-entry trend state, reset rules, continuation and support/resistance rejection conditions from the source.

Eligible long signals are `buySignal`; eligible short signals are `sellSignal`. Trap, sideways, range-break, spike, double-top/bottom and liquidity-pool labels are not standalone trades unless a separate experiment explicitly specifies them.

## 3. Data and MTF causality

Use Binance BTCUSDT Spot OHLCV, with 15m bars as the execution chart and 1m data to construct causal 1m/5m/15m context. Record exact retrieval time, UTC coverage, candle count, missing/duplicate bars and source endpoint.

At each 15m decision close, only use lower-timeframe bars that have already closed by that timestamp. For the 15m bias, use the just-closed 15m bar. Do not use future or still-forming bars. Document the mapping against Pine `request.security(... lookahead_off, gaps_off)`; if exact equivalence cannot be established, label the MTF mirror approximate and run an explicitly separate MTF-off comparison rather than presenting it as the default strategy.

Warm up indicators before counting signals. Do not backdate confirmed pivots: a pivot becomes available only after its right-side confirmation bars.

## 4. Execution and exits (isolated test assumptions)

- Signal is known only at the 15m candle close.
- Enter at the next 15m candle open; never at the signal candle close.
- Initial stop distance: 1.5 × ATR(14) measured at signal close.
- Profit target: 2.0R from actual entry price.
- Exit at the first stop/target touch; if both are touched in one candle and intrabar order is unknown, count the trade as stop-first (conservative).
- If neither barrier is touched, exit at the next opposite eligible SPII signal's next-bar open. If no opposite signal occurs, close at the final available candle close and mark it as an end-of-test exit.
- One position at a time; no pyramiding or same-bar reversal. After exit, only a later eligible signal may open a new position.
- Long and short positions are simulated symmetrically. No live orders.

These are research assumptions for this SPII test only. They do not change or inherit settings from the existing EMA 9/21 + ATR Paper Bot.

## 5. Costs and reporting

Report gross and net results at round-trip cost assumptions of 5, 10 and 20 basis points. Apply costs to both entry and exit consistently and disclose the exact implementation.

Required metrics:
- Number of long/short trades; wins, losses, breakeven and win rate.
- Gross/net total return, average trade, expectancy in R, profit factor, max drawdown, and exposure/time in market.
- Stop, target, opposite-signal and end-of-test exit counts.
- Long and short results separately.
- First 60 days versus final 30 days (for a 90-day sample), plus full sample.
- Signal counts, skipped/overlapping signals, and all data-quality exclusions.

Do not equate signal-direction hit rate with strategy win rate. Do not claim profitability from win rate alone.

## 6. Validation gates

1. Unit-test indicator calculations and state transitions on small deterministic fixtures.
2. Verify no lookahead in MTF mapping and pivot confirmation.
3. Check entry occurs strictly after signal close.
4. Test same-candle stop/target ambiguity and conservative stop-first handling.
5. Reconcile a sample of signal timestamps against the Pine source logic manually.
6. Run cost sensitivity and time-split stability checks.
7. Preserve raw input data hash, engine version/commit, protocol version and machine-readable trade ledger.

If any required MTF equivalence, source-data integrity or execution assumption is unresolved, do not publish a headline strategy result; report the blocker and retain the test as incomplete.

## 7. Acceptance boundary

A completed independent backtest does not prove Pine compilation, TradingView runtime equivalence, future performance, or production readiness. TradingView compile/replay and a separately reviewed paper-forward test remain pending.
