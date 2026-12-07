-- Run once in Supabase: Dashboard -> SQL Editor -> New query -> paste -> Run.
-- Creates the table the backend uses to save each user's resume analyses.

create table if not exists public.analyses (
    id               uuid primary key default gen_random_uuid(),
    user_id          uuid not null references auth.users (id) on delete cascade,
    filename         text not null default 'resume',
    ats_score        double precision not null default 0,
    keyword_match    double precision not null default 0,
    missing_keywords jsonb not null default '[]'::jsonb,
    analysis_result  jsonb not null default '{}'::jsonb,
    created_at       timestamptz not null default now()
);

create index if not exists analyses_user_created_idx
    on public.analyses (user_id, created_at desc);

-- Lock the table down: only the backend (using the secret key) can read or write it.
-- The backend itself filters every query by the signed-in user's id.
alter table public.analyses enable row level security;

-- New Supabase projects no longer expose tables to the API automatically.
-- Give the backend's secret key (service_role) access to this table.
grant select, insert, update, delete on table public.analyses to service_role;
