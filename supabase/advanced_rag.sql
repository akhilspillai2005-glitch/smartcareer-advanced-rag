create schema if not exists extensions;
create extension if not exists vector with schema extensions;

create table if not exists public.smartcareer_knowledge (
    id bigint generated always as identity primary key,
    content text not null,
    metadata jsonb not null
);

create table if not exists public.smartcareer_chunks (
    id bigint generated always as identity primary key,
    content text not null,
    metadata jsonb not null,
    embedding extensions.vector(384) not null
);

alter table public.smartcareer_knowledge enable row level security;
alter table public.smartcareer_chunks enable row level security;
revoke all on public.smartcareer_knowledge, public.smartcareer_chunks from anon, authenticated;
