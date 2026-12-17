import os,sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8824);B='http://127.0.0.1:8824/';errs=[]
MOCK=open('mock.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_page(viewport={'width':1280,'height':850});setup(h)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(800)
    bad=[]
    for tb in ['info','route','pack','notes','meals','crew']:
        h.click('[data-tab="%s"]'%tb);h.wait_for_timeout(250);h.click('#allTrips');h.wait_for_timeout(300)
        vis=h.evaluate("[...document.querySelectorAll('main section, section')].filter(s=>s.id&&s.id!=='vTrips'&&!s.hidden&&s.offsetParent!==null).map(s=>s.id)")
        if vis:bad.append((tb,vis))
        h.click('.trip');h.wait_for_timeout(500)
    print('Übersicht zeigt fremde Bereiche:',bad)
    b.close()
print(errs if not bad else ['fremde Bereiche sichtbar',bad]);srv.shutdown()
