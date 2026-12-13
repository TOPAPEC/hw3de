import sqlite3
from statistics import median
from time import perf_counter
from mart import db,sql

c=sqlite3.connect(':memory:',cached_statements=0)
c.executescript(sql('schema'))
a=db().execute('select * from events').fetchall()
c.executemany('insert into events values(?,?,?,?,?,?,?,?)',a)
c.execute('delete from dirty')
c.execute("insert into dirty values('2024-01-01')")
q=sql('daily')

def test():
    print(*[r[3] for r in c.execute('explain query plan '+q)],sep='\n')
    b=sorted(c.execute(q))
    t=[]
    for i in range(15):
        start=perf_counter()
        c.execute(q).fetchall()
        t.append((perf_counter()-start)*1000)
    print('median ms',round(median(t),4),'groups',len(b))
    return b

print('SQLite',sqlite3.sqlite_version)
for weeks in [1,1000]:
    if weeks>1:
        c.execute('drop index by_day')
        c.execute("""with recursive w(i) as (
            values(1) union all select i+1 from w where i<999
        )
        insert into events
        select id||'-'||i,datetime(ts,'+'||(7*i)||' days'),mag,place,lon,lat,depth_km,updated_at
        from events cross join w where date(ts)<'2024-01-08'""")
        c.execute("delete from dirty where day<>'2024-01-01'")
    print('rows',c.execute('select count(*) from events').fetchone()[0])
    x=test()
    c.execute(sql('index'))
    y=test()
    assert y==x
    print('same rows OK')
