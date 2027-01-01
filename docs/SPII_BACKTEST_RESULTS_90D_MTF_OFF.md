# SPII 90-Day Backtest Result — MTF-Off Variant

Status: research result; NOT production accepted.
Source indicator: `tradingview/SPII_MASTER_v2_0_Quality_Intelligence_Chart.pine`
Branch: `experiment/spii-supertrend-utbot`
Data: Binance Spot BTCUSDT 15m klines, public REST endpoint.
Coverage: 2026-10-03 00:15 UTC through 2027-01-01 16:15 UTC.
Bars: 8,705 unique candles; zero missing 15m intervals; zero duplicates after de-duplication.

## Tested variant and assumptions

This is explicitly an **MTF-OFF reference mirror**, not the default SPII configuration (which has 1m/5m/15m MTF enabled). Supertrend and UT filters OFF; ranked liquidity pools visual-only and not used as entry votes. The mirror follows the 15m chart logic for EMA20/50, DMI/ADX14, ADX floor 18, volume/SMA20 floor 1.15, prior 20-bar breakout, 5-left/5-right confirmed pivots, 0.7 ATR support/resistance proximity, 12-bar entry cooldown, trend state, continuation and rejection entries.

Execution: signal on confirmed 15m close; enter next 15m open; stop = 1.5 × signal ATR14; target = 2R (3 × ATR14) from actual entry; one position at a time; no same-bar reversal; stop-first if stop and target both touch in one candle; opposite eligible signal exits at next candle open; final open trade closed at last candle close. Costs applied multiplicatively as half the round-trip bps on each side.

## Results

Signals: 152 total (61 BUY, 91 SELL).
Executed trades: 139 (57 long, 82 short); overlapping signals while a position was open were not opened.

| Round-trip cost | Wins | Losses | Win rate | Net compounded return* | Profit factor | Max drawdown* |
|---:|---:|---:|---:|---:|---:|---:|
| 5 bps | 48 | 91 | 34.53% | -2.92% | 0.959 | 9.47% |
| 10 bps | 48 | 91 | 34.53% | -9.44% | 0.847 | 13.51% |
| 20 bps | 47 | 92 | 33.81% | -21.20% | 0.667 | 22.73% |

Exit counts: 89 stop, 45 target, 5 opposite-signal; no remaining end-of-test position in this run.
First 60-day / final 30-day trade counts: 92 / 47. This file does not claim split-period profitability; those segment returns still need a separate ledger-level calculation.

*Returns and drawdown compound each trade's full notional return sequentially (not a fixed-risk position-sizing model). They are not account-equity projections. Fees/slippage are represented only by the stated round-trip bps assumption.

## Validation and limitations

- Deterministic Python unit checks: 8 passed (EMA, Wilder RMA, ATR, confirmed-pivot timing, closed-HTF index boundary, stop-first collision, target exit, and transaction-cost effect).
- Historical event data were fetched from Binance public klines; zero interval gaps were observed in the retrieved 15m series.
- This is an independent Python reference mirror, NOT TradingView Strategy Tester output and NOT a Pine compiler/runtime test.
- MTF was OFF. It does not validate the default MTF-enabled SPII. 1m/5m closed-candle alignment and exact `request.security(... lookahead_off, gaps_off)` equivalence remain pending.
- The DMI/ADX, Pine built-in initialization parity, signal timestamps and state transitions still need direct bar-by-bar reconciliation against TradingView.
- Results are negative at all three cost assumptions; no strategy acceptance, profitability claim, or live-trading readiness is justified.
- Preserve the original indicator and existing UMII EMA 9/21 + ATR Paper Bot unchanged. Paper/research only.

## Decision

**FAIL — do not accept this SPII 15m MTF-OFF strategy variant for paper deployment as a validated profitable strategy.** Improve/research the signal logic only in the experiment branch, then repeat untouched-period and MTF-on validation with a full trade ledger.
