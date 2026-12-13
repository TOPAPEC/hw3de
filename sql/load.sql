insert into events values(?,?,?,?,?,?,?,?)
on conflict(id) do update set
    ts=excluded.ts, mag=excluded.mag, place=excluded.place,
    lon=excluded.lon, lat=excluded.lat, depth_km=excluded.depth_km,
    updated_at=excluded.updated_at
where excluded.updated_at > events.updated_at;
