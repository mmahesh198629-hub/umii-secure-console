-- TradingView Test Bridge: isolated, append-only signal evidence store.
create table if not exists public.tradingview_test_events (
  id bigint generated always as identity primary key,
  event_hash text not null unique,
  event_id text not null,
  source text not null default 'tradingview',
  symbol text not null,
  exchange text,
  timeframe text not null,
  signal text not null check (signal in ('BUY','SELL','NO_TRADE','TRAP','SIDEWAYS','SPIKE_RISK','EXIT_WARNING')),
  bar_time timestamptz not null,
  received_at timestamptz not null default now(),
  price numeric,
  payload jsonb not null default '{}'::jsonb,
  processing_status text not null default 'RECEIVED' check (processing_status in ('RECEIVED','VALIDATED','REJECTED','ANALYZED')),
  constraint tradingview_test_events_event_id_nonempty check (length(event_id) between 1 and 160),
  constraint tradingview_test_events_symbol_nonempty check (length(symbol) between 1 and 40),
  constraint tradingview_test_events_timeframe_nonempty check (length(timeframe) between 1 and 12)
);
create index if not exists tradingview_test_events_bar_time_idx
  on public.tradingview_test_events (symbol, timeframe, bar_time desc);
create index if not exists tradingview_test_events_received_idx
  on public.tradingview_test_events (received_at desc);
alter table public.tradingview_test_events enable row level security;
revoke all on table public.tradingview_test_events from anon, authenticated, public;
grant all on table public.tradingview_test_events to service_role;
comment on table public.tradingview_test_events is
  'Isolated TradingView webhook evidence inbox. Paper/research only; never used to place orders.';
