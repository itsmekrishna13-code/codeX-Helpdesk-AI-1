-- codeX Helpdesk — Supabase schema (Run in SQL editor)
-- NOTE: embedding dim = 768 (Gemini embedding-001). Model badla to dim badalna.

create extension if not exists vector;

-- ===== Tables =====
create table if not exists documents (
  id bigint generated always as identity primary key,
  title text not null,
  source_link text,                  -- NEVER real college URL; generic label only
  category text not null,            -- admission | fees | exam | timetable | notices | events
  version int not null default 1,
  last_updated timestamptz not null default now(),
  created_at timestamptz not null default now()
);

create table if not exists chunks (
  id bigint generated always as identity primary key,
  document_id bigint references documents(id) on delete cascade,
  content text not null,
  embedding vector(768) not null,
  language text not null default 'en',
  page int,
  category text,
  created_at timestamptz not null default now()
);

create table if not exists chat_logs (
  id bigint generated always as identity primary key,
  session_id text not null,
  question text not null,
  answer text not null,
  confidence real,
  latency_ms int,
  language text,
  created_at timestamptz not null default now()
);

create table if not exists feedback (
  id bigint generated always as identity primary key,
  chat_log_id bigint references chat_logs(id) on delete cascade,
  rating text not null check (rating in ('up', 'down')),
  comment text,
  created_at timestamptz not null default now()
);

create table if not exists notices (
  id bigint generated always as identity primary key,
  title text not null,
  link text,
  date date not null default current_date,
  category text not null,
  created_at timestamptz not null default now()
);

-- ===== Indexes =====
create index if not exists idx_chunks_category on chunks(category);
create index if not exists idx_chunks_doc on chunks(document_id);
-- pgvector ANN (dim >= 2000 pe IVFFlat/HNSW; 768 pe ye theek)
create index if not exists idx_chunks_embedding on chunks using ivfflat (embedding vector_cosine_ops) with (lists = 100);
create index if not exists idx_chat_logs_session on chat_logs(session_id, created_at);
create index if not exists idx_notices_date on notices(date desc);

-- ===== Vector search function (P2 me use hoga) =====
create or replace function match_chunks(
  query_embedding vector(768),
  match_count int default 4,
  filter_category text default null
)
returns table (
  id bigint,
  document_id bigint,
  content text,
  language text,
  page int,
  category text,
  similarity float
)
language sql stable as $$
  select c.id, c.document_id, c.content, c.language, c.page, c.category,
         1 - (c.embedding <=> query_embedding) as similarity
  from chunks c
  where (filter_category is null or c.category = filter_category)
  order by c.embedding <=> query_embedding
  limit match_count;
$$;

-- ===== RLS: sab tables pe ON, koi anon policy NAHI (sirf service_key backend se) =====
alter table documents enable row level security;
alter table chunks    enable row level security;
alter table chat_logs enable row level security;
alter table feedback  enable row level security;
alter table notices   enable row level security;
