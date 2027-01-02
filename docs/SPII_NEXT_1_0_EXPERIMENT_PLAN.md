# SPII Next — Experimental Indicator (current source: 1.2)

## Purpose
A clean, independent TradingView Pine v6 research prototype. It is not derived from SPII Master 3.0 and does not alter the existing EMA 9/21 + ATR Paper Bot.

## Data boundary
This script reads TradingView chart OHLCV only. Pine cannot securely read private UMII/Supabase order-flow or cross-exchange evidence directly. This is therefore an independent chart-data prototype, not yet the full UMII Intelligence Engine.

## Current logic
- Trend structure: EMA 20/50/200 and DMI/ADX.
- Entry candidates: confirmed breakout or EMA20 pullback reclaim/rejection.
- Quality gate: volume ratio, candle body, ATR/ADX availability.
- Higher-timeframe confirmation: dynamically selects completed higher timeframes for 1m, 5m and 15m chart testing. The current request.security expression offsets the HTF bias by one completed HTF bar and uses lookahead_on; this needs TradingView runtime/replay verification.
- Regime warnings: sideways compression, spike risk, bull trap and bear trap.
- Cooldown prevents repeated nearby entries.
- BUY and SELL are separate alerts. Warnings are separate alerts and are not entries.

## Important limitations
- Experimental baseline, not a profitable or validated strategy.
- No 95% win-rate claim. Win rate must be measured from a reproducible strategy backtest with next-bar execution, stops, targets, fees and slippage.
- HTF realtime/historical behaviour still needs TradingView chart verification.
- No true bid/ask delta, order-book depth, liquidations, funding, OI, or private UMII data.
- TradingView compiler/runtime was not available during authoring. Compilation and alert delivery must be verified in TradingView before treating this prototype as test-ready.
- Paper-only research.

## First test procedure
1. Add this script to BTCUSDT.
2. Test 1m, then 5m, then 15m separately.
3. Create one alert for SPII NEXT BUY and one for SPII NEXT SELL, trigger Once per bar close.
4. Keep SIDEWAYS / SPIKE / TRAP alerts off initially; they are diagnostic warnings, not required for the first BUY/SELL capture.
5. Webhook URL: https://ewboezcnkhqpvbmqxyix.supabase.co/functions/v1/tradingview-test-bridge
6. Alert message JSON template (replace token locally; never post the secret in chat):
{
  "token": "YOUR_SUPABASE_WEBHOOK_SECRET",
  "event_id": "SPII-NEXT-BUY-{{ticker}}-{{interval}}-{{time}}",
  "symbol": "{{ticker}}",
  "exchange": "{{exchange}}",
  "timeframe": "{{interval}}",
  "signal": "BUY",
  "bar_time": "{{time}}",
  "price": {{close}}
}
For SELL, change the event_id prefix and signal to SELL.
7. Confirm an event arrives in the bridge before expanding the test.

## Acceptance gates
- Pine compile success in TradingView.
- BUY and SELL alerts each verified end-to-end.
- At least 100 completed trades per timeframe before preliminary statistics; larger independent samples required for robust conclusions.
- Report gross and net win rate, expectancy, profit factor, max drawdown, trade count, long/short split, fees/slippage sensitivity, and out-of-sample results.
- Keep SPII 3.0 and the existing Paper Bot unchanged.

## Screenshot-driven revision (2027-01-02)
- HTF direction gate revised: the higher/major timeframe must agree with direction, while the nearer HTF may be neutral but must not oppose it. This is intended to permit a 1m SELL candidate when 15m is DOWN and 5m is FLAT, subject to all local trend/quality rules. It does not force a SELL.
- SIDEWAYS warning now marks entry into the regime instead of every bar.
- SIDEWAYS is edge-triggered. SPIKE and trap warnings have separate cooldowns; current defaults are timeframe-dependent (1m: 15 bars for spike/trap and 10 for early spike; 5m: 8/5; 15m and above: 4/3).
- Trap warning now requires a rejection wick of at least 35% of candle range and volume ratio at/above the configured minimum.
- These are logic revisions only. TradingView compile, chart replay, alert delivery and performance are still unverified. No win-rate result is claimed.

## Version 1.1 engineering update (2027-01-02)
- Higher-timeframe bias now references the previous completed HTF candle with `[1]` and `lookahead_on` to avoid using a developing HTF candle.
- Added RSI directional momentum checks; BUY and SELL thresholds are separate.
- Added optional VWAP location confirmation (default OFF).
- Added optional combined Supertrend + UT-style ATR trailing-state confirmation (default OFF). These are explicitly treated as one correlated ATR evidence family, not two independent votes.
- Relaxed the entry trend gate from requiring full EMA20/50/200 alignment to EMA20/50 structure plus price and DMI/ADX, so early directional continuation can be evaluated. This may increase false signals and must be measured.
- Added RSI / ATR tool status to the diagnostics panel.
- Alert titles remain SPII NEXT BUY/SELL, but TradingView alerts are snapshots: after installing the revised script, the user must recreate alerts before new logic is used.

## Verification status after 1.1 update
- Source-level checks confirmed the presence of completed-HTF indexing, RSI, VWAP, Supertrend, UT-style stop, and separate SELL momentum logic.
- No TradingView Pine compiler or authenticated chart replay was run here. Pine compile, runtime behaviour, alert delivery and performance remain unverified.
- No measured win rate is claimed. The 95% goal remains aspirational; strategy backtest and out-of-sample validation are required.

## Follow-up logic correction (2027-01-02)
- Code review found the initial 1.1 entry expressions still referenced the old full EMA20/50/200 trend booleans, so the intended earlier-entry relaxation was not actually active. Corrected BUY/SELL setup gates to use EMA20/50 direction, close relative to EMA20, directional DMI, and ADX at/above floor OR rising versus prior bar. EMA200 remains in the dashboard regime context, not a hard entry gate.
- SELL diagnostic now mirrors the actual EMA20/50 + price + DI + ADX/volume/HTF requirements rather than incorrectly requiring EMA200 alignment.
- This is a logic correction, not evidence of improved profitability. TradingView compilation, chart replay and backtest remain outstanding.

## Version 1.2 engineering update (2027-01-02)
- Reworked local trend continuation so a valid EMA20/50 + directional DI structure can qualify when ADX is at/above its floor OR rising, instead of requiring full EMA200 alignment.
- Separated volume gates: breakout requires the configured stronger volume ratio; EMA20 pullback continuation uses a lower participation threshold to avoid suppressing all continuation entries.
- Higher-timeframe bias now blocks only when the major or nearer completed HTF explicitly opposes the local direction; neutral HTF states no longer automatically block early trend development.
- Reworked SPIKE WATCH to require a recent Bollinger-width squeeze, ATR expansion above its configured threshold, ATR turning upward, and volume building versus the prior bar. It is an expansion-risk watch after measurable volatility/participation changes begin, not a forecast that guarantees a future spike. It can still trigger late or miss abrupt news-driven moves.
- Kept CONFIRMED SPIKE separate and based on realised range expansion plus abnormal volume.
- Added separate realtime BULL/BEAR TRAP WATCH markers/alerts. These may repaint or disappear before candle close; confirmed trap labels/alerts remain close-confirmed and are not represented as early signals.
- Reduced independent warning cooldowns to permit a new distinct event sooner while still limiting label clutter.
- TradingView compile, realtime alert behaviour, chart replay, and strategy performance are not verified in this environment. No win-rate claim is made.

- Follow-up tuning: default RSI gates relaxed to 50/50 and require RSI slope to agree with direction, rather than demanding an extreme RSI level. EMA20 pullback reclaim/rejection also requires close direction to agree with the prior close.
- These changes are candidate refinements only; they must be evaluated for false positives and net expectancy before acceptance.


## Source review correction (2027-01-02)
- Replaced the earlier mixed sideways/range-compression pre-spike condition with a recent Bollinger-width squeeze followed by ATR expansion, rising ATR, and building volume.
- The configured ATR expansion threshold remains active. The watch is intentionally treated as a risk-transition heuristic; it does not claim to predict an unobservable future event.
- Static review only. Pine compilation, chart replay, and historical performance remain unverified.


## Version 1.2 follow-up: provisional entry watches (2027-01-02)
- Added separate realtime BUY? and SELL? setup-watch markers/alerts when the same local structure, momentum, quality and HTF gates are temporarily met before the active candle closes.
- Confirmed BUY/SELL signals remain bar-close confirmed and retain the existing cooldown. Provisional watches can disappear or flip before close and must not be treated as confirmed entries.
- These watches are intended to expose developing setups earlier, not to claim predictive accuracy. Users should keep provisional alerts separate from confirmed entry alerts during evaluation.
- No TradingView compile, replay or performance verification has been completed for this change.


## Follow-up review correction (2027-01-02)
- Realtime TRAP WATCH is now suppressed when the corresponding confirmed trap condition is already true, preventing a provisional and confirmed trap label from appearing together on the same bar.
- Corrected stale documentation for the higher-timeframe request method and timeframe-dependent warning cooldowns.
- This is a display/documentation consistency fix only. Pine compilation, realtime replay, alert delivery and performance remain unverified.


## Timeframe guard correction (2027-01-02)
- HTF confirmation is explicitly supported only on the intended 1m, 5m and 15m chart intervals. On chart intervals above 15m, the HTF direction gate is bypassed rather than accidentally treating 60m/240m as higher timeframes when they are lower than the chart.
- The dashboard reports HTF as unavailable above 15m. This does not change the intended 1m/5m/15m mapping.
- Static source checks only; TradingView compilation and replay remain pending.


## SPIKE WATCH transition refinement (2027-01-02)
- Replaced the broad “recent squeeze at any point in lookback” trigger with a squeeze-release transition: the prior bar must still meet the Bollinger-width squeeze threshold, while the current width expands versus the prior bar. ATR expansion, rising ATR and building volume remain additional gates.
- This is a stricter transition heuristic, not a forecast. It may reduce late/repeated alerts but can miss gradual or abrupt volatility expansions; it requires chart replay calibration.
- No performance claim is made. Pine compilation, replay and alert delivery remain unverified.


## Intrabar entry-watch review (2027-01-02)
- Confirmed BUY/SELL remain gated by barstate.isconfirmed. Provisional BUY?/SELL? are explicitly evaluated only while the realtime bar is unconfirmed, so they are not historical confirmed-entry markers.
- The provisional markers are separate from confirmed entries and may disappear or reverse before candle close. Their alert frequency should be evaluated separately from confirmed bar-close alerts.
- This source-level review did not establish non-repainting behaviour for the provisional watches; repainting is expected by design. Confirmed signals still require TradingView replay and alert verification.


## Entry-versus-risk priority correction (2027-01-02)
- Source review found that the dashboard could show BUY/SELL on a candle that also met a confirmed trap, confirmed spike, or pre-spike risk condition, because entry decisions were evaluated with priority over the risk text.
- Entry signals and provisional entry watches are now gated by a shared entryRiskClear condition. Active pre-spike, confirmed spike, or confirmed bull/bear trap conditions suppress both directions of entry/watch; the risk state therefore takes priority over an entry.
- This is a conservative risk filter and may suppress otherwise valid continuation entries during volatile conditions. It is a candidate behaviour change requiring replay calibration, not a proven accuracy improvement.
- Static source review only. TradingView compile, realtime replay, alerts and measured performance remain unverified.


## Direction-specific entry cooldown (2027-01-02)
- Review found that the prior single shared entry cooldown meant a confirmed BUY could temporarily block a valid SELL reversal, and a SELL could block a BUY reversal.
- Replaced the shared timer with independent BUY and SELL cooldown timers. Repeated signals in the same direction remain throttled by the configured cooldown, while an opposite-direction signal is no longer blocked solely by the previous direction's timer.
- This may allow faster reversal recognition but does not prove the reversal is valid; all normal structure, momentum, HTF, data-quality and active-risk gates still apply.
- Static source review only. TradingView compile, replay, alert behaviour and performance remain unverified.


## Major-trend continuation pullback coverage review (2027-01-02)
- The prior continuation setup required the pullback wick to touch EMA20 only. In a sustained trend, a controlled pullback can reach EMA50 and reject/reclaim without touching EMA20, so that specific continuation opportunity could be missed.
- BUY continuation now permits a pullback touch of EMA20 or EMA50, while still requiring a bullish close back above EMA20 and the existing trend, DI, momentum, volume, HTF, quality and risk gates. SELL is symmetric: a touch of EMA20 or EMA50, followed by a bearish close back below EMA20, with existing bearish gates intact.
- This broadens pullback detection; it may also admit deeper/weaker pullbacks. It is a candidate adjustment, not a verified improvement. Test both trend continuation and reversal/chop cases in TradingView replay before accepting.
- Static source checks only. TradingView compile, replay, alerts and measured win rate remain unverified.


## Deep-pullback range filter (2027-01-02)
- Follow-up review identified that allowing any EMA50 touch could broaden continuation entries into weak or compressed conditions that do not meet the general sideways detector's combined threshold.
- EMA20 pullbacks remain eligible under existing gates. A pullback extending to EMA50 now additionally requires ADX at least four points above the configured minimum and EMA20/EMA50 spread at least 1.25 times the configured compression threshold. BUY and SELL rules are symmetric.
- This is a stricter filter for deeper pullbacks; it may reduce range-market false entries but can also miss legitimate slower trends. The multipliers are heuristic defaults and require replay calibration.
- Static source checks only. TradingView compilation, chart replay, alert delivery and measured performance remain unverified.


## SPIKE WATCH squeeze-state precision correction (2027-01-02)
- Source review found the release trigger used `squeezeRecent[1]`, which means a squeeze occurred somewhere in the lookback window ending on the prior bar; it did not guarantee the immediately preceding bar itself was still squeezed.
- Changed the transition condition to `squeezeNow[1]`: the prior bar must meet the active Bollinger-width squeeze threshold, and the current bar must leave that squeeze with width increasing. ATR expansion, rising ATR, building volume and the large-spike exclusion remain required.
- This makes the code match the documented immediate squeeze-release definition and may reduce stale/late alerts. It may also miss releases after a brief pause; replay calibration is still required.
- Static source review only. TradingView compilation, replay, alert delivery and measured performance remain unverified.


## SIDEWAYS-to-trend ignition gate review (2027-01-02)
- Review found that a genuine range breakout could be blocked by two gates at once: the chart still classified as SIDEWAYS, and the fast/medium EMA trend structure had not yet separated. This can delay the first entry until after part of the move.
- Added a narrowly scoped early ignition exception for both directions. While SIDEWAYS, a breakout may pass the regime and trend-structure gates only when the prior range is broken on candle close, breakout volume meets the existing threshold, ADX is rising, and DI agrees with breakout direction. All other quality, RSI momentum, VWAP/ATR, HTF, risk and cooldown gates remain active.
- This may admit earlier range escapes but can also accept failed breakouts; existing trap/risk checks and replay validation remain essential. It is not a prediction before close: confirmed entries still require bar close, while provisional watches may repaint intrabar.
- Static source checks only. TradingView compile, replay, alert delivery and measured performance remain unverified.


## Provisional trap/entry conflict filter (2027-01-02)
- Audit found realtime TRAP WATCH markers were not included in the provisional entry-watch suppression gate. A developing EMA reclaim/rejection setup could therefore show BUY?/SELL? at the same time as a provisional trap warning.
- Added a separate intrabar entry-watch risk gate that suppresses BUY?/SELL? whenever either provisional bull- or bear-trap watch is active. Confirmed BUY/SELL still use the confirmed-risk gate; confirmed traps remain handled at candle close.
- This removes contradictory provisional prompts without making an unconfirmed trap cancel a later confirmed entry automatically. Both watch types may still repaint by design.
- Static source check only. No TradingView compiler or chart replay is available in this environment, so compilation, alert behaviour and performance are not verified.


## Prior-regime ignition correction (2027-01-02)
- Whole-source audit found an edge case in the early ignition exception: it required the breakout candle itself to still be classified SIDEWAYS. A valid breakout can simultaneously lift ADX or EMA spread enough to make the current bar TRANSITION, disabling the exception precisely on the breakout candle.
- The ignition test now checks whether the immediately preceding completed bar was SIDEWAYS (`sideways[1]`) while retaining current-bar breakout, volume, rising-ADX and directional-DI requirements. This permits a breakout candle to leave the range and still qualify for the early ignition trend gate.
- This does not remove the remaining confirmation filters (momentum/RSI, HTF, ATR/VWAP options, quality, risk and cooldown). It remains a heuristic; it may still miss breakouts if the prior regime was not labelled SIDEWAYS or another gate rejects the setup.
- Static logic review only; TradingView compilation and chart replay are still required. No performance result is inferred.
