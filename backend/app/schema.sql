create table if not exists products (
    id serial primary key,
    name text not null unique,
    price_cents integer not null check (price_cents > 0),
    stock integer not null check (stock >= 0)
);

create table if not exists customers (
    id serial primary key,
    email text not null unique,
    country text not null,
    created_at timestamptz not null default now()
);

create table if not exists orders (
    id serial primary key,
    customer_id integer not null references customers(id),
    total_cents integer not null check (total_cents >= 0),
    status text not null default 'paid',
    created_at timestamptz not null default now()
);

create table if not exists order_items (
    id serial primary key,
    order_id integer not null references orders(id) on delete cascade,
    product_id integer not null references products(id),
    quantity integer not null check (quantity > 0),
    unit_price_cents integer not null check (unit_price_cents > 0)
);

create table if not exists tickets (
    id serial primary key,
    title text not null,
    customer_email text not null,
    priority text not null default 'medium' check (priority in ('low', 'medium', 'high')),
    status text not null default 'new' check (status in (
        'new', 'triaged', 'fixing', 'review', 'awaiting_approval',
        'deploying', 'resolved', 'rejected', 'failed', 'rolled_back')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

alter table tickets add column if not exists body text not null default '';
alter table tickets add column if not exists route text check (route in ('support', 'engineer', 'growth'));
alter table tickets add column if not exists reply_draft text;
alter table tickets add column if not exists needs_human boolean not null default false;
alter table tickets add column if not exists claimed_at timestamptz;

create table if not exists agent_runs (
    id serial primary key,
    ticket_id integer not null references tickets(id) on delete cascade,
    agent text not null check (agent in ('manager', 'support')),
    status text not null default 'running' check (status in ('running', 'ok', 'error')),
    model text not null,
    tokens_in integer not null default 0,
    tokens_out integer not null default 0,
    latency_ms integer,
    error text,
    created_at timestamptz not null default now()
);

create table if not exists run_steps (
    id serial primary key,
    run_id integer not null references agent_runs(id) on delete cascade,
    kind text not null,
    detail jsonb not null default '{}',
    created_at timestamptz not null default now()
);

alter table tickets add column if not exists pr_url text;
alter table tickets add column if not exists fix_error text;
alter table agent_runs drop constraint if exists agent_runs_agent_check;
alter table agent_runs add constraint agent_runs_agent_check
    check (agent in ('manager', 'support', 'engineer', 'reviewer', 'growth'));
alter table agent_runs alter column ticket_id drop not null;  -- growth runs have no ticket

create table if not exists audit_log (
    id serial primary key,
    ticket_id integer not null references tickets(id) on delete cascade,
    action text not null,
    sha text not null,
    created_at timestamptz not null default now()
);

create table if not exists memories (
    id serial primary key,
    ticket_id integer not null unique references tickets(id) on delete cascade,
    content text not null,
    verified boolean not null default true,
    expires_at timestamptz not null default now() + interval '180 days',
    created_at timestamptz not null default now()
);

create table if not exists experiments (
    id serial primary key,
    title text not null,
    hypothesis text not null,
    action text not null,
    metric text not null check (metric in ('orders', 'revenue', 'customers')),
    success_criteria text not null,
    evidence text not null,
    metrics jsonb not null,
    status text not null default 'proposed' check (status in ('proposed', 'approved', 'rejected')),
    created_at timestamptz not null default now()
);
