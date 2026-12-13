select date(ts) as day,
    case when depth_km < 20 then 0 when depth_km < 70 then 1 else 2 end as depth,
    case when mag >= 6 then 6 when mag >= 5.5 then 5.5 else 5 end as m,
    count(*) as n, sum(depth_km) as km, max(mag) as peak
from dirty cross join events
where date(ts)=date(dirty.day) and mag >= 5
group by 1,2,3;
