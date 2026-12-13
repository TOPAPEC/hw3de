import csv
import json
import sqlite3
import sys
from pathlib import Path

def sql(name):
    return Path('sql',name+'.sql').read_text(encoding='utf8')

def db():
    f=Path('.env')
    name = f.read_text(encoding='utf-8-sig').strip().split('=',1)[1] if f.exists() else 'seismo.db'
    return sqlite3.connect(name)

def load(c,path):
    with open(path,encoding='utf8',newline='') as f, c:
        a=csv.reader(f)
        next(a)
        c.executemany(sql('load'),a)
        days=[r[0] for r in c.execute('select day from dirty order by 1')]
        c.execute('delete from daily where day in (select day from dirty)')
        c.execute('insert into daily '+sql('daily'))
        c.execute('delete from dirty')
    return days

def export(c):
    a=c.execute('select day,depth,m,n,km,peak from daily order by 1,2,3').fetchall()
    s=Path('template.html').read_text(encoding='utf8')
    Path('dashboard.html').write_text(s.replace('DATA_ROWS',json.dumps(a)),encoding='utf8',newline='\n')

if __name__=='__main__':
    c=db()
    c.executescript(sql('schema')+sql('index'))
    for f in sys.argv[1:] or ['data/b01.csv','data/rest.csv','data/b02.csv']:
        print(f,load(c,f))
    for r in c.execute('select * from daily order by 1,2,3'):
        print(*r)
    export(c)
    c.close()
