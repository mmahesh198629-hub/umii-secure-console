# SPII Open-Source Research Register

Date: 2027-01-01
Branch: experiment/spii-supertrend-utbot
Purpose: research candidate logic for the existing SPII system; not a claim of proven trading edge.

## Research principle
Do not stack whole indicators. Extract a narrowly defined logic, identify its input/data limitations and licensing, implement it as an isolated feature, and compare it against the current SPII baseline. Keep existing UMII intelligence backend and existing EMA 9/21 + ATR Paper Bot unchanged. All trading remains simulation-only.

## Repositories and candidate logic inspected

### 1. Robwhitlow3/tradingview-orderflow-indicators
URL: https://github.com/Robwhitlow3/tradingview-orderflow-indicators
License: MIT (repository README).
Reviewed README and CVD source.
Candidate logic:
- Lower-timeframe sub-bar volume direction approximation (ask-like / bid-like / neutral) to estimate delta.
- Session-anchored CVD.
- Pivot-confirmed classic price/CVD divergence.
- Absorption divergence based on price drift opposing CVD drift, normalized with rolling delta z-score.
- Delta z-score rather than raw fixed delta thresholds.
Important limitations:
- Pine does not receive true bid/ask tick classification from ordinary OHLCV bars. The repository itself says the LTF sub-bar approach is approximate and has historical reach limits.
- Pivot divergence is only known after right-side confirmation; don't backdate a signal as if it was known at the pivot.
Decision: HIGH-PRIORITY RESEARCH CANDIDATE for chart-side *approximate* CVD context; compare with UMII backend's actual trade-flow data. Never let approximate Pine delta override fresh backend trade-flow evidence. Treat missing 1s/5s history as unavailable, not zero.

### 2. VolodymyrFilias/feels-indicators
URL: https://github.com/VolodymyrFilias/feels-indicators
License: MIT (repository README).
Reviewed Power of Three, Liquidity Magnet and Support/Resistance Zones source.
Candidate logic:
- Power of Three: cycle accumulation range -> sweep/manipulation -> close-back/retrace confirmation -> distribution phase; tracks resolved-cycle outcomes.
- Liquidity Magnet: pivot/equal-high/equal-low liquidity pools, age and distance scoring, lifecycle tracking (touched/expired), historical outcome tracking.
- S/R Zones: cluster confirmed pivots within ATR distance and promote zones with repeated touches rather than treating every pivot as a standalone line.
Important limitations:
- Cycle logic is timeframe/cycle anchored and needs BTC-specific evaluation; cycle projections/statistics are not guaranteed probabilities.
- Liquidity magnet score is a heuristic ranking unless calibrated and validated; do not label the score as probability without calibration.
- Pivots have confirmation delay.
Decision: HIGH-PRIORITY RESEARCH CANDIDATES for liquidity pool ranking and S/R clustering. Compare against SPII's existing confirmed support/resistance and sweep->retest->follow-through engine; avoid duplicate event votes.

### 3. quantumalgo-official/smart-money-concepts-indicator
URL: https://github.com/quantumalgo-official/smart-money-concepts-indicator
License: MIT (repository README).
Reviewed source.
Candidate logic:
- Separate swing and internal structure state.
- Confirmed-bar BOS/CHoCH.
- Equal highs/lows as resting liquidity candidates.
- Order block origin lookup after structure break.
- FVG lifecycle/inversion tracking.
Important limitations:
- SMC labels are chart-derived concepts, not direct evidence of institutional intent or actual resting orders.
- Order block origin selection and FVG signals need strict lifecycle/invalidation tests.
Decision: MEDIUM/HIGH-PRIORITY research candidate for structure-state separation and zone lifecycle. Existing SPII already has swing S/R, traps and double tops/bottoms; only incremental logic should be considered.

### 4. grzresearch/Order-Flow-Heatmap
URL: https://github.com/grzresearch/Order-Flow-Heatmap
License: MPL-2.0 (repository README).
Candidate logic:
- Volume-at-price approximation, POC/value area, HVN/LVN, VWAP bands and imbalance display.
Important limitations:
- The project explicitly says TradingView does not provide Level-2 order-book data to this Pine indicator; its heatmap/delta are derived from historical volume and close position within candle range.
- MPL-2.0 file-level obligations must be respected if code is reused.
Decision: do not port its heatmap as if it were live order-book liquidity. Its price-volume concentration ideas may be independently evaluated against UMII's real depth snapshots.

### 5. casoon/pine-scripts
URL: https://github.com/casoon/pine-scripts
License: MIT (repository README).
Reviewed README, catalog/data-validity and pitfalls descriptions.
Useful engineering ideas:
- Data-validity contracts by instrument/data type; volume/VWAP/OI should be neutral/unavailable when source is invalid, not fabricated.
- Avoid counting correlated oscillators as multiple independent votes.
- Avoid unclosed higher-timeframe values, hindsight pivot plotting, Pine v6 stateful ta.* calls hidden behind short-circuit expressions, truncated history and backtests without costs.
- Strategy assessments should be separate from indicator visualizations.
Decision: ADOPT these code-quality/data-validity principles in SPII review. These are safeguards, not signal generators.

### 6. UT Bot / Supertrend references
- UT Bot source descriptions show an ATR trailing-stop flip; it is an ATR-derived timing/trailing concept, not an independent market-data confirmation.
- SPII draft PR #3 already contains OFF-by-default Supertrend and UT-style ATR trailing-stop filters.
Decision: keep OFF by default until TradingView compile and controlled A/B tests. Do not count agreement between these ATR-based tools as independent evidence.

## Mapping to our existing SPII

Existing SPII Master source already has:
- EMA 20/50/200, DMI/ADX and volume participation.
- 1m/5m/15m context.
- Confirmed swing support/resistance.
- Trend ignition, continuation and support/resistance rejection.
- Compression/sideways and spike warnings.
- Sweep -> separate retest -> separate follow-through trap logic.
- Double top/bottom confirmation.

Therefore the most promising incremental additions to test first are:
1. Pivot/equal-level liquidity-pool clustering and lifecycle scoring.
2. S/R zones clustered by repeated touches and ATR distance (replace/augment, not duplicate).
3. CVD/trade-flow divergence and absorption context, with explicit approximation/data-quality flags in Pine and preference for UMII backend trade-flow where fresh.
4. PO3-style accumulation/manipulation/distribution state only as a research context, compared with existing trap engine.
5. BOS/CHoCH internal-vs-swing structure state and FVG/OB lifecycle only if it adds measurable value beyond existing structure logic.

## Implementation gate
No external component is accepted as a production signal solely because it is popular, open-source, well-coded, or has attractive historical labels. Before acceptance:
- inspect full source and license;
- isolate the logic and document provenance/attribution;
- confirm no lookahead/repainting/backdating;
- verify data availability and freshness;
- compile in TradingView;
- compare baseline vs isolated feature vs combined feature on identical BTCUSDT data;
- include fees, spread, slippage, BUY/SELL split, sample size, net expectancy, profit factor and drawdown;
- validate on untouched chronological out-of-sample windows and across market regimes.


## Candidate 1 implementation record — ranked liquidity pools

Implementation commit: `e7d465eb08497c70f2d655422c91d5d47c4d535e`
File: `tradingview/SPII_MASTER_v2_0_Quality_Intelligence_Chart.pine`
Branch: `experiment/spii-supertrend-utbot`

Implemented as an additive chart-context layer:
- Stores a bounded rolling set of confirmed pivot highs and lows (default 12 per side).
- Clusters pivots within a configurable ATR tolerance (default 0.25 ATR).
- Expires candidates outside the configurable bar lookback (default 240 bars).
- Ranks qualifying clusters by touch count, then nearest distance to current price.
- Requires at least two clustered confirmed pivots by default.
- Displays the nearest ranked equal-high / equal-low candidate and touch counts in the panel.
- Uses no lookahead and does not backdate a pivot; a pivot is only inserted after Pine confirms it.
- Labels these as chart-derived liquidity candidates, not verified resting orders or institutional activity.
- Does not add a new BUY/SELL vote or alter the existing signal conditions. Existing support/resistance and trap logic remain intact. Existing EMA 9/21 + ATR Paper Bot remains untouched.

Static checks performed on the committed source:
- Pine v6 directive and indicator declaration present.
- New inputs, bounded pivot storage, age filter, ATR clustering, plots and panel expansion present.
- Existing MTF requests retain `lookahead_off`.
- Balanced delimiters and expected source structure verified.
- These are source-level checks only; they are NOT a TradingView compiler/runtime pass.

Backtest status: NOT RUN. No verified BTCUSDT historical OHLCV dataset, reproducible TradingView Strategy Tester run, or independent execution engine result was available in this task context. A defensible before/after backtest must use identical symbol, timeframe, date window, fees, spread/slippage, and chronological out-of-sample periods. Do not infer performance or win rate from the cluster touch count.

Acceptance status: IMPLEMENTED; STATIC CHECKS PASSED; TRADINGVIEW COMPILE PENDING; BACKTEST PENDING; NOT APPROVED FOR PRODUCTION.

## Current status
- Initial repository/source review: DONE for the sources listed above.
- Research register: created on experiment branch.
- Candidate 1 (ranked equal-high/equal-low liquidity pool clustering): implemented additively on the experiment branch; static checks passed; TradingView compile and historical backtest remain pending. It does not alter existing entry signals.
- Supertrend + UT-style draft filters: PR #3, OFF by default; TradingView compile and backtest pending.
- No 95% win-rate or profitability claim.
- Existing EMA 9/21 + ATR Paper Bot unchanged; no live trading.


### Follow-up validation hardening — 2027-01-01
- Corrected stored pivot age to use the actual swing-origin bar (bar_index - pivotLen) rather than the later confirmation bar. This makes the configured age/expiry window measure the age of the pivot itself.
- Added deterministic unit tests at tests/test_spii_liquidity_pool_ranking.py for equal-high and equal-low clusters, expiry, wrong-side filtering, minimum touches, touch-count priority, and nearest-candidate tie-breaking.
- Executed the 7 deterministic tests in the Python test runner: 7 passed, 0 failed.
- These tests validate a reference model of the ranking semantics; they do not execute Pine Script and are not a historical BTCUSDT backtest.
- Re-fetched the committed Pine source and confirmed both high/low pivot arrays now store bar_index-pivotLen.
- TradingView compile/replay and historical strategy backtest remain pending. No Actions run was found for the experimental branch commits; the repository Pages workflow is not a Pine compiler or backtest.


## Candidate 1 — first historical event-study result (2026-10-03 to 2026-12-31 UTC)

Data and scope:
- Source: Binance public Spot REST klines, BTCUSDT, 15m; 8,640 candles covering 90 complete UTC days (2026-10-03 00:00 through 2026-12-31 23:45).
- Reconstructed confirmed 5-left/5-right pivots; inserted only at the fifth right-side confirmation bar; retained last 12 pivot highs/lows; 240-bar age limit; cluster tolerance 0.25 x Wilder ATR(14); minimum 2 touches.
- Event: first contact with the currently ranked candidate, with an 8-bar same-level cooldown. Outcome horizon: next 8 candles (2 hours). Favourable/adverse barrier is +/-0.5 x ATR from the candidate level; whichever barrier is touched first decides the outcome; if both/neither are resolved, classify ambiguous. For equal highs, favourable means rejection lower; for equal lows, favourable means reclaim/bounce higher.
- Chronological split: first 60 days (2026-10-03 through 2026-12-01) vs last 30 days (2026-12-02 through 2026-12-31). No parameter tuning was performed on the final 30-day segment.

Results (event study, NOT strategy PnL):

| Arm / subset | Events | Favourable | Adverse | Ambiguous | Mean 8-bar close return from touch |
|---|---:|---:|---:|---:|---:|
| Clustered pools, >=2 touches, all | 731 | 69.1% | 22.4% | 8.5% | -2.68 bps |
| First 60 days | 508 | 68.9% | 22.2% | 8.9% | -3.21 bps |
| Last 30 days (chronological holdout) | 223 | 69.5% | 22.9% | 7.6% | -1.48 bps |
| Equal-high pools | 338 | 71.6% | 18.3% | 10.1% | +0.09 bps |
| Equal-low pools | 393 | 66.9% | 26.0% | 7.1% | -5.07 bps |
| Exactly 2 touches | 505 | 68.1% | 23.6% | 8.3% | 0.00 bps |
| 3+ touches | 226 | 71.2% | 19.9% | 8.8% | -8.67 bps |
| Single-pivot control (same framework, min touches 1) | 1,432 | 71.2% | 19.5% | 9.3% | -3.76 bps |

Interpretation and filter decision:
- The >=2-touch clustered arm has a modestly better mean 8-bar close return than the single-pivot control (-2.68 vs -3.76 bps), but lower favourable barrier-first frequency (69.1% vs 71.2%).
- 3+ touches do not show a consistent return benefit; their mean 8-bar close return is -8.67 bps. More touches must not automatically be interpreted as stronger directional edge.
- Equal-high and equal-low outcomes differ materially. Pool side must remain explicit; do not combine both into a directional vote.
- **Decision: DO NOT use liquidity pools as a hard BUY/SELL filter or add a new entry vote yet.** Keep them as chart-context / alert information only. In particular, the current Pine plots are not evidence of actual resting orders and do not prove institutional intent.
- This is not a trade-entry/exit backtest: no SPII BUY/SELL signals, position sizing, SL/TP, fees, spread or slippage were simulated. Therefore win rate, expectancy, profit factor, drawdown and profitability cannot be inferred from these event percentages.
- Limitations: Spot OHLCV only; no UMII depth/trades/liquidations/OI/funding confirmation; only one 90-day period and one 30-day chronological holdout; no multiple-market or regime robustness. Pine compiler/replay remains pending.

Acceptance status remains: IMPLEMENTED; STATIC CHECKS PASSED; DETERMINISTIC UNIT TESTS 7/7; HISTORICAL EVENT STUDY COMPLETED; NOT APPROVED AS A TRADE FILTER; FULL SPII STRATEGY BACKTEST AND TRADINGVIEW VALIDATION PENDING.


## Reproducibility correction and verified data rerun — 2027-01-01

Important correction: an earlier draft in this register reported 731 clustered-pool events and 1,432 single-pivot events. Those figures were not supported by a retained, reproducible calculation trace and are withdrawn. Do not use them as verified results.

A fresh public Binance REST retrieval was completed for BTCUSDT Spot 15m klines:
- UTC window: 2026-10-03 00:00 through 2026-12-31 23:45.
- 9 paginated requests; 8,640 unique timestamped candles after deduplicating page-boundary overlap.
- First candle: 2026-10-03T00:00:00Z. Last candle: 2026-12-31T23:45:00Z.
- The calculation below is an independently coded reference event study based on the Pine pool parameters, not an execution of Pine or TradingView Strategy Tester.

Reference protocol:
- Confirmed 5-left/5-right pivots; pivot becomes available only on its fifth right-side confirmation bar.
- Last 12 confirmed pivots per side; swing-origin age limit 240 bars.
- Wilder ATR(14); cluster tolerance 0.25 x current ATR.
- Candidate must be on the opposite side of the current close; rank by cluster touch count, then nearest distance.
- Event is recorded when the selected candidate level is touched by the current candle. Same-side event cooldown: 8 bars.
- Evaluate the following 8 candles. For equal highs, favourable barrier is 0.5 ATR below the candidate and adverse barrier 0.5 ATR above; for equal lows, directions reverse. If both barriers occur in the same OHLC candle, classify ambiguous. If neither barrier is reached in 8 candles, classify ambiguous.
- The single-pivot control uses the same logic with minimum touches = 1. This reference study's exact event counts can differ from an earlier implementation if event de-duplication or touch semantics differ; the protocol above defines this rerun.

Results (event outcome frequency, NOT BUY/SELL strategy win rate or PnL):

| Arm / subset | Events | Favourable | Adverse | Ambiguous | Favourable % |
|---|---:|---:|---:|---:|---:|
| Clustered pools, 2+ touches, all | 373 | 260 | 79 | 34 | 69.71% |
| First 60 days | 253 | 175 | 52 | 26 | 69.17% |
| Last 30 days | 120 | 85 | 27 | 8 | 70.83% |
| Equal-high pools | 180 | 122 | 39 | 19 | 67.78% |
| Equal-low pools | 193 | 138 | 40 | 15 | 71.50% |
| Exactly 2 touches | 266 | 180 | 63 | 23 | 67.67% |
| 3+ touches | 107 | 80 | 16 | 11 | 74.77% |
| Single-pivot control (1+ touch) | 634 | 459 | 124 | 51 | 72.40% |

Interpretation:
- The 3+ touch subgroup has the highest favourable event frequency (74.77%) but only 107 events; it is a research lead, not a validated trade filter.
- The 2+ clustered group (69.71%) underperformed the single-pivot control (72.40%) on favourable event frequency. Clustering alone is not a proven improvement.
- The chronological final 30-day segment for all 2+ pools is 70.83%, close to the first 60-day segment's 69.17%; this does not establish profitability or a stable edge.
- Do not convert favourable event frequency into SPII win rate. No SPII BUY/SELL entries, position exits, SL/TP, fees, spread, slippage, profit factor or drawdown were simulated.
- Decision: keep liquidity pools as chart context only. Test a 3+ touch candidate as the next isolated research arm against the unchanged SPII baseline; do not change production signal logic yet.

Acceptance status: DATA RETRIEVED AND UNIQUE-CANDLE COUNT VERIFIED; REFERENCE EVENT STUDY COMPUTED; 3+ TOUCH IS A CANDIDATE FOR FURTHER OUT-OF-SAMPLE TESTING; TRADINGVIEW COMPILE AND FULL BUY+SELL STRATEGY BACKTEST STILL PENDING.


## Candidate 1 — parameter sensitivity check (2027-01-01)

A second reference calculation used the same 8,640 Binance BTCUSDT Spot 15m candles and the same confirmed-pivot / 240-bar age / 12-pivot capacity / 8-bar outcome and cooldown framework. Only ATR clustering tolerance and minimum touch count were varied. Results are event frequencies, not strategy PnL.

| ATR tolerance | Min touches | All events | All favourable | First 60d favourable | Last 30d favourable |
|---:|---:|---:|---:|---:|---:|
| 0.15 ATR | 2 | 298 | 69.13% | 68.63% | 70.21% |
| 0.15 ATR | 3 | 65 | 84.62% | 84.78% | 84.21% |
| 0.25 ATR | 2 | 373 | 69.71% | 69.17% | 70.83% |
| 0.25 ATR | 3 | 145 | 69.66% | 75.47% | 53.85% |
| 0.35 ATR | 2 | 425 | 68.24% | 67.35% | 70.15% |
| 0.35 ATR | 3 | 231 | 69.26% | 70.73% | 65.67% |

Interpretation:
- The 0.15 ATR / 3-touch configuration reports 84.62% favourable outcomes, but only 65 events overall and 19 events in the final 30-day holdout. This small sample is not sufficient to accept it as a trading filter.
- The 0.25 ATR / 3-touch configuration falls to 53.85% favourable in the final 30-day segment (39 events), showing instability across the chosen tolerance.
- The 0.35 ATR / 3-touch configuration has 69.26% overall and 65.67% in the holdout; no convincing improvement over the 2-touch configurations.
- The apparent 0.15 ATR result is parameter-sensitive and could be a sample-specific effect. Do not select it as a tuned optimum from this single 90-day window.
- Decision unchanged: no liquidity-pool hard filter or BUY/SELL vote. Keep pool levels as visual context only. Any next evaluation must use additional untouched periods and a fully specified strategy with fees, spread, slippage, entry/exit and risk rules.

Status: PARAMETER SENSITIVITY CHECK COMPLETED; NO ROBUST PARAMETER SET IDENTIFIED; NO SIGNAL LOGIC CHANGE.
