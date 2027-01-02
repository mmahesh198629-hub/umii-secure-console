# TradingView Test Bridge (isolated)

## Purpose
Receive TradingView alert webhooks as immutable research evidence for SPII/UMII comparison. This is not a broker connector and cannot place, modify, or cancel orders.

## Data path
TradingView alert -> `tradingview-test-bridge` Supabase Edge Function -> `public.tradingview_test_events`.

Stored fields include symbol, exchange, timeframe, signal, bar timestamp, received timestamp, optional price, and a payload with the shared token removed. Duplicate payloads are idempotently ignored by SHA-256 event hash.

## Security
- Configure the Edge Function secret `TRADINGVIEW_WEBHOOK_SECRET` with a randomly generated value of at least 24 characters.
- Put the same value in the TradingView alert JSON `token` field. Do not use an exchange API key, password, or account credential.
- Never commit the secret to GitHub, Pine source, or screenshots.
- The endpoint uses `verify_jwt=false` only because TradingView cannot attach a Supabase user JWT; the request body is authenticated with the dedicated shared secret.
- Table access is revoked from `anon`, `authenticated`, and `public`; only the Edge Function service role writes.
- Rotate the shared secret if it is exposed.

## TradingView alert message template
Replace the placeholder with the secret configured in Supabase. The Pine script must expose the matching alert condition/plot placeholders before enabling an alert.

```json
{
  "token": "REPLACE_WITH_TRADINGVIEW_WEBHOOK_SECRET",
  "event_id": "{{ticker}}:{{interval}}:{{time}}:BUY",
  "symbol": "{{ticker}}",
  "exchange": "{{exchange}}",
  "timeframe": "{{interval}}",
  "signal": "BUY",
  "bar_time": "{{time}}",
  "price": "{{close}}",
  "source": "SPII"
}
```

Create separate BUY and SELL alerts with matching signal/event_id values. Use `alert.freq_once_per_bar_close` or the TradingView UI's once-per-bar-close setting for confirmed-bar validation. Early intrabar signals must be labelled separately and must not be mixed with confirmed-bar statistics.

## Health check
GET the function URL. Expected response:
`{"ok":true,"service":"tradingview-test-bridge","mode":"paper_evidence_only"}`

## Current limitations
- This receiver stores webhook events; it does not fetch TradingView charts or historical candles.
- A read-only authenticated dashboard/RPC and signal-vs-UMII comparison worker are subsequent tasks.
- Pine alert conditions and placeholders must be checked against the exact SPII source before enabling production alerts.
- Do not treat received events as validated trades or a verified win rate.
- No live trading or broker credentials are supported.
