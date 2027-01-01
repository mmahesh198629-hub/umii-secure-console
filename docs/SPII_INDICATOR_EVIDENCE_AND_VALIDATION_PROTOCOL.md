# SPII Indicator Evidence Review & Validation Protocol

Status: research/design note only. No profitability claim. No TradingView compile or historical replay has been completed by this document.

## Objective
Select components only when they demonstrate repeatable incremental value for BTC/USDT. The aspirational 95% win-rate target is not a promise or acceptance criterion by itself. Optimize for positive net expectancy, robust risk-adjusted returns, controlled drawdown, and useful signal quality. A high win rate with rare large losses is a failure.

## Evidence review (external research)
- Gerritsen et al. (2020), *The profitability of technical trading rules in the Bitcoin market*, Finance Research Letters. Reports trading-range breakout rules with forecasting/risk-adjusted value especially in strongly trending subperiods; other tested rules did not consistently outperform buy-and-hold. DOI: 10.1016/j.frl.2019.08.011.
- Deprez & Frömmel (2024), *Are simple technical trading rules profitable in bitcoin markets?*, International Review of Financial Analysis. Tests 75,360 rules, accounts for transaction costs and data-mining, and evaluates out-of-sample portfolios; selected rules can outperform risk-return-wise out of sample. DOI: 10.1016/j.iref.2024.05.003.
- Jin, Jung & Song (2024), *Do technical trading rules outperform the simple buy-and-hold strategy in the cryptocurrency market?* Reports that single indicators and pairs of indicators did not outperform buy-and-hold across 99 cryptocurrencies in its tested setup. DOI: 10.1108/JDQS-08-2023-0021.
- Silantyev (2019), *Order flow analysis of cryptocurrency markets*, Digital Finance. Reports trade-flow imbalance explains contemporaneous crypto price changes better than aggregate order-flow imbalance in the studied BitMEX data. DOI: 10.1007/s42521-019-00007-w.
- Alexander, Heck & Kaeck (2022), *Price Discovery in Bitcoin: The Role of Limit Orders*. Reports material roles for limit-order activity, order-book imbalance, and information from other exchanges. SSRN: 4150979.
- Kitvanitphasu et al. (2026), *Bitcoin wild moves: Evidence from order flow toxicity and price jumps*, Research in International Business and Finance. Studies links between VPIN/order-flow toxicity and Bitcoin price jumps. DOI: 10.1016/j.ribaf.2025.103163.

These studies use different periods, venues, sampling frequencies and strategies. They do not prove that any indicator, parameter set, or 95% win rate will work in this SPII implementation.

## Component hypotheses to test (not assumed winners)
1. Price structure / trading-range breakout: candidate primary trigger for trend expansion.
2. EMA structure + DMI/ADX: trend/regime context; avoid treating correlated moving-average variants as independent votes.
3. Volume participation: confirm whether a breakout has participation; compare against price-only baseline.
4. Supertrend: ATR-derived trend-state filter; test incremental value and entry delay.
5. UT-style ATR trailing stop: independent implementation of a common ATR trailing-stop concept, not proprietary UT Bot source; test incremental value and whipsaw rate.
6. RSI / Bollinger bandwidth: regime and overextension/compression context; must not blindly veto strong trend continuation.
7. Trade-flow imbalance, order-book imbalance, spread/depth changes, liquidation and cross-exchange divergence: higher-priority microstructure evidence when fresh, synchronized and available.
8. Support/resistance reclaim, sweep/retest/follow-through: structural event hypotheses; test false-breakout rate and confirmation delay.
9. ATR: volatility sizing / invalidation distance, not a directional predictor by itself.

## Required controlled comparison
Use identical candles, timestamps, entry timing, exits, position sizing, cooldown, fee model and slippage assumptions for every arm:
- A: current SPII baseline.
- B: A + Supertrend only.
- C: A + UT-style ATR stop only.
- D: A + both filters.
- E: A + breakout/volume/structure context (ablation if not already present).
- F: A + available validated microstructure features (separate arm; do not silently mix missing/stale feeds).

Do not change the existing EMA 9/21 + ATR Paper Bot. This experiment is confined to the SPII indicator/research layer.

## Validation rules
- Chronological split; no random shuffling. Tune on an earlier training window, select on validation, report untouched later out-of-sample results. Add walk-forward windows where possible.
- Report BUY and SELL separately and together.
- Segment by trending up, trending down, sideways/compression, high-volatility/spike and low-liquidity conditions.
- Include realistic fees, spread and slippage; use the same assumptions for every arm.
- Report trade count, win rate, average win/loss, net expectancy per trade, profit factor, max drawdown, exposure, average holding time, missed/late entries and false-signal rate.
- Show confidence intervals / uncertainty where possible. Do not select a strategy based on a tiny sample; target at least 100 trades per comparison arm overall and disclose sparse regime samples.
- Check lookahead/repainting, candle-close semantics, duplicate signals, same-bar ambiguity, survivorship/data gaps and parameter sensitivity.
- Keep a permanent untouched test set. No repeated tuning against the final test set.
- A filter is retained only if it improves net out-of-sample expectancy or materially reduces risk without unacceptable trade loss, and its benefit persists across multiple windows and both relevant directions.
- If evidence is weak, contradictory or data quality is poor, output WAIT / NO TRADE rather than force a setup.

## Current implementation status
- Optional Supertrend and UT-style ATR trailing-stop filters were added to a draft branch in PR #3, OFF by default.
- Static source checks verified presence of the calculations, toggles, BUY/SELL filtering and panel fields.
- TradingView Pine Editor compilation and chart replay: NOT DONE.
- Historical baseline vs component ablation backtest: NOT DONE.
- No win-rate, profitability, or production-readiness claim is made.
- Paper Bot unchanged; no live orders or live trading.

## Next task sequence
1. Compile the draft Pine source in TradingView and fix any compiler errors.
2. Replay BTCUSDT on 1m/5m/15m with both directions and representative regimes.
3. Obtain consistent historical data and run controlled A–D comparisons with fees/slippage.
4. Review results and keep only components that pass out-of-sample acceptance.
5. Update the master tracker only after evidence and verification are complete.
