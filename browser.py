from pathlib import Path
from playwright.sync_api import sync_playwright
from mart import db,sql

c=db()
with sync_playwright() as p:
    b=p.chromium.launch()
    page=b.new_page(viewport={'width':1360,'height':860},device_scale_factor=1.5)
    page.goto(Path('dashboard.html').resolve().as_uri())
    for m in [5,5.5,6,5]:
        page.locator('button[value="'+str(m)+'"]').click()
        def nums(s):
            return [float(x.replace(',','.')) for x in page.locator(s).all_text_contents()]
        a=nums('.value')
        r=c.execute(sql('bi'),[m]).fetchone()
        assert tuple(a)==r
        days=dict(c.execute('select day,sum(n) from daily where m>=? group by day',[m]))
        h=dict(c.execute('select depth,sum(n) from daily where m>=? group by depth',[m]))
        d=nums('.bar-n')
        g=nums('.count')
        assert d==[days.get(x,0) for x, in c.execute('select distinct day from daily order by day')]
        assert g==[h.get(i,0) for i in range(3)]
        print('M >=',m,'BI',a,'SQL',r,'days',d,'depth',g,'OK')
        page.screenshot(path=f'evidence/m{m}.png',full_page=True)
    b.close()
