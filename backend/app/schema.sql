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
