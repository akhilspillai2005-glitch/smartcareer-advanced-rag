-- V0.5: audit trail for allow-listed LangChain agent tool calls.
-- Apply in the Supabase SQL Editor after reviewing the project permissions.

create table if not exists public.agent_action_logs (
    id bigint generated always as identity primary key,
    run_id text not null,
    actor text not null,
    tool_name text not null,
    input_summary jsonb not null default '{}'::jsonb,
    status text not null check (status in ('success', 'error', 'rejected')),
    result_summary jsonb not null default '{}'::jsonb,
    error_type text,
    created_at timestamptz not null default now()
);

create index if not exists agent_action_logs_run_id_idx
    on public.agent_action_logs (run_id, created_at);

create index if not exists agent_action_logs_created_at_idx
    on public.agent_action_logs (created_at desc);

alter table public.agent_action_logs enable row level security;

-- The backend connects with the server-side PostgreSQL connection string.
-- Do not grant anon/authenticated access to this audit table.
revoke all on public.agent_action_logs from anon, authenticated;
