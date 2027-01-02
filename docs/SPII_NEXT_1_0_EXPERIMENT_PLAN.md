# SPII Next 1.0 — Experimental Indicator

## Purpose
A clean, independent TradingView Pine v6 research prototype. It is not derived from SPII Master 3.0 and does not alter the existing EMA 9/21 + ATR Paper Bot.

## Data boundary
This script reads TradingView chart OHLCV only. Pine cannot securely read private UMII/Supabase order-flow or cross-exchange evidence directly. This is therefore an independent chart-data prototype, not yet the full UMII Intelligence Engine.

## Current logic
- Trend structure: EMA 20/50/200 and DMI/ADX.
- Entry candidates: confirmed breakout or EMA20 pullback reclaim/rejection.
- Quality gate: volume ratio, candle body, ATR/ADX availability.
- Higher-timeframe confirmation: dynamically selects higher timeframes for 1m, 5m and 15m chart testing; request.security uses lookahead_off.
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
- SPIKE RISK and trap warnings are edge-triggered and have independent cooldowns (8 bars for spike; 12 bars for each trap type).
- Trap warning now requires a rejection wick of at least 35% of candle range and volume ratio at/above the configured minimum.
- These are logic revisions only. TradingView compile, chart replay, alert delivery and performance are still unverified. No win-rate result is claimed.
