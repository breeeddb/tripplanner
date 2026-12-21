import os,sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8826);B='http://127.0.0.1:8826/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock2.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('dialog',lambda d:d.accept())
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
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(500)
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    c=b.new_page(viewport={'width':390,'height':844});setup(c);c.goto(url);c.wait_for_timeout(2200)
    if c.is_visible('#nameDlg'):c.locator('#nNames button',has_text='Jonas').click();c.wait_for_timeout(300)
    if c.is_visible('#avNo'):c.click('#avNo')
    c.wait_for_timeout(1500)
    print('member docs',[{k2:v2 for k2,v2 in v.items() if k2 in('name','seen')} and (v.get('name'),bool(v.get('seen'))) for k,v in DB.items() if '/members/' in k])
    h.click('[data-tab="crew"]');h.wait_for_timeout(1500)
    rows={x.locator('h3').inner_text().split('\n')[0]:(x.locator('.onl').inner_text() if x.locator('.onl').count() else '-') for x in h.locator('#crewList .mate').all()}
    print('host sieht',rows)
    h.evaluate("X(`(()=>{const a=MEMS.get(P.id);a.forEach(m=>{if(m.name==='Jonas')m.seen=Date.now()-2*3600e3});render()})()`)");h.wait_for_timeout(300)
    print('vor 2 Std',[x.inner_text() for x in h.locator('#crewList .onl').all()])
    h.locator('#crewList').screenshot(path=O+'online_host.png')
    c.click('[data-tab="crew"]');c.wait_for_timeout(500);print('crew sieht online-Angaben',c.locator('#crewList .onl').count())
    b.close()
print(errs);srv.shutdown()
