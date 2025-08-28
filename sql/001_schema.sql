create table
    if not exists companies (
        id serial primary key,
        name text not null,
        ats text not null check (ats in ('greenhouse')),
        token text not null,
        unique (name)
    );

create table
    if not exists jobs (
        id bigserial primary key,
        company_id int references companies (id) on delete cascade,
        external_id text not null,
        title text,
        location text,
        remote boolean default false,
        url text,
        description text,
        scraped_at timestamptz default now (),
        unique (company_id, external_id)
    );