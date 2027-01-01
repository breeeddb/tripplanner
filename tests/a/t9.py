import os
import sys
sys.path.insert(0,'.')
from fragen import ja
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8796);B='http://127.0.0.1:8796/';errs=[]
MOCK=open('mock.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H');h.on('dialog',lambda d:d.accept())
    h.goto(B+'host.html');h.wait_for_timeout(1200)
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten 2027');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('[data-tab="notes"]');h.wait_for_timeout(200)
    h.fill('#nTitle','Fähre Bodø – Moskenes');h.fill('#nText','Abfahrt 15:00, Check-in 45 min vorher\n- Tickets: https://www.torghatten-nord.no\n- Platz ist nicht reservierbar\nFrüh da sein!');h.fill('#nLinks .ln >> nth=0','Fahrplan');h.fill('#nLinks .lu >> nth=0','torghatten-nord.no/fahrplan');h.click('#nAdd .ok');h.wait_for_timeout(500)
    h.fill('#nTitle','Notfallnummern');h.fill('#nText','- Notruf Norwegen: 112\n- Polizei: 112');h.check('#nPin');h.click('#nAdd .ok');h.wait_for_timeout(500)
    h.fill('#nText','Hütte in Å buchen');h.click('#nAdd .ok');h.wait_for_timeout(500)
    print('order',[x.inner_text().split('\n')[0] for x in h.locator('#nList .note').all()],'count',h.inner_text('#noteCount'))
    print('db notes',len([v for k,v in DB.items() if '/comments/' in k and v.get('t')=='#note']))
    h.locator('[data-nup]').last.click();h.wait_for_timeout(300);print('after up',[x.inner_text().split('\n')[0] for x in h.locator('#nList .note').all()])
    h.locator('[data-nedit]').nth(1).click();h.wait_for_timeout(200);h.fill('[data-nform] .ft','Fähre Bodø → Moskenes');h.click('[data-nform] .ok');h.wait_for_timeout(400)
    h.evaluate("document.getElementById('nList').scrollIntoView()");h.wait_for_timeout(200);h.screenshot(path=os.environ.get('OUT','out')+'/n_host.png')
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400)
    f.click('[data-tab="notes"]');f.wait_for_timeout(300)
    print('crew sees',[x.inner_text().split('\n')[0] for x in f.locator('#nList .note').all()],'form hidden',not f.is_visible('#nAdd'),'tools',f.locator('[data-nedit]').count(),'links',f.locator('#nList a').count())
    f.wait_for_timeout(300)
    f.fill('#nTitle','Supermarkt Svolvær');f.fill('#nText','Coop hat bis 22 Uhr offen');print('crew pin hidden',not f.is_visible('#nPinL'));f.click('#nAdd .ok');f.wait_for_timeout(800)
    print('crew list',[x.inner_text().split('\n')[0] for x in f.locator('#nList .note').all()],'crew tools',f.locator('[data-nedit]').count())
    h.wait_for_timeout(800);print('host sees',[x.inner_text().replace('\n',' / ')[:60] for x in h.locator('#nList .note').all()])
    h.locator('#nList .note',has_text='Supermarkt').locator('[data-nedit]').click();h.wait_for_timeout(200);h.fill('[data-nform] .fx','Coop Extra hat bis 23 Uhr offen');h.click('[data-nform] .ok');h.wait_for_timeout(1000)
    print('crew after host edit',f.locator('#nList .note',has_text='Supermarkt').inner_text().replace('\n',' / '))
    h.locator('#nList .note',has_text='Hütte').locator('[data-ndel]').click();ja(h);h.wait_for_timeout(1000);print('crew after delete',f.locator('#nList .note').count(),'db',len([v for k,v in DB.items() if '/comments/' in k and v.get('t')=='#note']))
    f.locator('#tabs').screenshot(path=os.environ.get('OUT','out')+'/n_tabs.png');f.evaluate("document.getElementById('vNotes').scrollIntoView()");f.screenshot(path=os.environ.get('OUT','out')+'/n_crew.png')
    b.close()
print(errs);srv.shutdown()
