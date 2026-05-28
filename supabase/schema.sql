-- Market Pulse schema

create extension if not exists "uuid-ossp";

-- Watchlist: tickers a user is tracking
create table watchlist (
  id              uuid primary key default uuid_generate_v4(),
  user_id         uuid not null,
  ticker          text not null,
  sector_etf      text not null,          -- e.g. 'XLK', 'XLF'
  move_threshold  numeric not null default 2.0,  -- % threshold, default 2%
  added_at        timestamptz not null default now(),
  unique (user_id, ticker)
);

-- Move events: one row per detected significant move
create table move_events (
  id                uuid primary key default uuid_generate_v4(),
  ticker            text not null,
  date              date not null,
  price_change_pct  numeric not null,       -- e.g. 3.47 = +3.47%
  spy_change_pct    numeric,                -- SPY move same day
  sector_change_pct numeric,               -- sector ETF move same day
  yield_delta_bps   numeric,               -- 10Y yield change in basis points
  vix_level         numeric,               -- VIX at close
  raw_context       jsonb,                 -- full context blob sent to LLM
  created_at        timestamptz not null default now(),
  unique (ticker, date)
);

-- Causes: ranked causal attribution for each move event
create table causes (
  id              uuid primary key default uuid_generate_v4(),
  event_id        uuid not null references move_events(id) on delete cascade,
  rank            smallint not null,        -- 1 = primary cause
  category        text not null check (category in (
                    'MACRO', 'SECTOR', 'COMPANY_SPECIFIC', 'SYMPATHY', 'NARRATIVE'
                  )),
  confidence      numeric check (confidence between 0 and 1),
  attribution_pct numeric check (attribution_pct between 0 and 100),
  headline        text not null,
  evidence        text[] not null default '{}',
  unique (event_id, rank)
);

-- Ticker history: daily OHLCV for charting and move detection
create table ticker_history (
  ticker   text not null,
  date     date not null,
  close    numeric not null,
  volume   bigint,
  primary key (ticker, date)
);

-- Indexes for common query patterns
create index on move_events (ticker, date desc);
create index on move_events (date desc);
create index on causes (event_id);
create index on ticker_history (ticker, date desc);
