create table if not exists events (
    id text primary key not null,
    ts text not null,
    mag real not null,
    place text,
    lon real, lat real,
    depth_km real not null,
    updated_at text not null
);

create table if not exists daily (
    day text not null,
    depth integer not null,
    m real not null,
    n integer not null,
    km real not null,
    peak real not null,
    primary key(day,depth,m)
);

create temp table if not exists dirty(day text primary key);

create temp trigger if not exists added after insert on events
begin
    insert into dirty values(date(new.ts)) on conflict do nothing;
end;

create temp trigger if not exists changed after update on events
begin
    insert into dirty values(date(old.ts)), (date(new.ts)) on conflict do nothing;
end;
