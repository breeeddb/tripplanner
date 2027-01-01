import os,sys
sys.path.insert(0,'.')
from fragen import ja
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8825);B='http://127.0.0.1:8825/';errs=[]
MOCK=open('mock.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
notes=lambda:sorted((v.get('title'),v.get('text'),v.get('who'),bool(v.get('pin'))) for k,v in DB.items() if '/comments/' in k and v.get('t')=='#note')
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_page(viewport={'width':1280,'height':850});setup(h)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(800)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(500)
    h.click('[data-tab="notes"]');h.fill('#nTitle','Host-Notiz');h.fill('#nText','vom Host');h.click('#nAdd button[type=submit]');h.wait_for_timeout(600)
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    c=b.new_page(viewport={'width':390,'height':844});setup(c);c.goto(url);c.wait_for_timeout(2000)
    if c.is_visible('#nameDlg'):c.locator('#nNames button',has_text='Jonas').click();c.wait_for_timeout(300)
    if c.is_visible('#avNo'):c.click('#avNo')
    c.click('[data-tab="notes"]');c.fill('#nTitle','Meine Notiz');c.fill('#nText','von Jonas');c.click('#nAdd button[type=submit]');c.wait_for_timeout(800)
    cards=c.locator('#nList article').all()
    print('crew tools',[(x.locator('h3,b').first.inner_text()[:20] if x.locator('h3,b').count() else '', x.locator('[data-nedit]').count(), x.locator('[data-ndel]').count(), x.locator('[data-npin]').count()) for x in cards])
    own=c.locator('#nList article',has_text='Meine Notiz');own.locator('[data-nedit]').click();c.wait_for_timeout(300)
    print('pin option for crew',c.locator('[data-nform] .fp').count())
    c.locator('[data-nform] .fx').fill('von Jonas (geändert)');c.locator('[data-nform] button[type=submit]').click();c.wait_for_timeout(800)
    print('after edit',notes())
    c.locator('#nList article',has_text='Meine Notiz').locator('[data-ndel]').click();ja(c);c.wait_for_timeout(800)
    print('after delete',notes())
    h.wait_for_timeout(800);print('host sees',[x.inner_text().split('\n')[0] for x in h.locator('#nList article').all()])
    b.close()
print(errs);srv.shutdown()
