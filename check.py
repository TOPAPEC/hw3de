import sqlite3
from collections import defaultdict
from mart import sql,load,db

def check(c):
    a=c.execute('select * from daily order by 1,2,3').fetchall()
    assert a and all(None not in r and r[3]>0 for r in a)
    assert len({r[:3] for r in a})==len(a)

    d=defaultdict(list)
    for t,m,k in c.execute('select ts,mag,depth_km from events'):
        if m>=5:
            key=t[:10], (k>=20)+(k>=70), max(x for x in [5,5.5,6] if x<=m)
            d[key].append((m,k))
    assert len(d)==len(a)
    for day,h,m,n,km,p in a:
        b=d[day,h,m]
        assert n==len(b) and abs(km-sum(k for _,k in b))<1e-6 and p==max(x for x,_ in b)
    print('keys, nulls, counts, depths, peaks OK',len(a),'groups',sum(r[3] for r in a),'events')
    return a

if __name__=='__main__':
    c=sqlite3.connect(':memory:')
    c.executescript(sql('schema')+sql('index'))
    for i,f in enumerate(['b01','rest','b02','b02']):
        days=load(c,'data/'+f+'.csv')
        print(f,'updated:',days)
        a=check(c)
        if f=='rest':
            old=a
            print('before:',a[:3])
        elif i==2:
            assert days==['2024-01-01']
            assert a[4:]==old[3:]
            assert old[1][-1]==5.8 and a[1][-1]==5.9
            assert a[3][1:4]==(2,5,1)
            print('after:',a[:4])
            new=a
        elif i==3:
            assert not days and a==new
            print('repeat OK')
    disk=db()
    assert check(disk)==new
    print('saved daily matches replay')
    for m in [5,5.5,6]:
        r=disk.execute(sql('bi'),[m]).fetchone()
        s=disk.execute('select count(*),round(avg(depth_km),1),max(mag) from events where mag>=?',[m]).fetchone()
        assert r==s
        print('M >=',m,'daily:',r,'events:',s)
