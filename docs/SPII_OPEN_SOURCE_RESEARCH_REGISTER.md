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

## Current status
- Initial repository/source review: DONE for the sources listed above.
- Research register: created on experiment branch.
- New external logic integrated into SPII source from these repositories: NOT YET. This is intentional until the first candidate is fully mapped against existing SPII to prevent duplication and untested regressions.
- Supertrend + UT-style draft filters: PR #3, OFF by default; TradingView compile and backtest pending.
- No 95% win-rate or profitability claim.
- Existing EMA 9/21 + ATR Paper Bot unchanged; no live trading.
