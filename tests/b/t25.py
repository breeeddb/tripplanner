import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8812);B='http://127.0.0.1:8812/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock2.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
def login(pg,m,pw):pg.fill('#liMail',m);pg.fill('#liPw',pw);pg.click('#liOk');pg.wait_for_timeout(1500)
def nm(pg):
    for _ in range(10):
        if pg.is_visible('#nameDlg'):
            if pg.locator('#nNames button').count():pg.locator('#nNames button').first.click()
            else:pg.fill('#nIn','Jonas');pg.click('#nameForm .ok')
            pg.wait_for_timeout(300)
            if pg.is_visible('#avNo'):pg.click('#avNo');pg.wait_for_timeout(300)
            return
        pg.wait_for_timeout(200)
def trips(pg):
    nm(pg)
    if pg.is_visible('#allTrips'):pg.click('#allTrips');pg.wait_for_timeout(400)
    return [x.inner_text().strip().split('\n')[0] for x in pg.locator('.hh .ht,.trip').all()]
def share(h,title):
    if h.is_visible('#allTrips'):h.click('#allTrips');h.wait_for_timeout(300)
    h.locator('.hh,.trip',has_text=title).click();h.wait_for_timeout(800);h.click('#shareBtn');h.wait_for_timeout(800);u=h.input_value('#shareUrl');return u
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim')
    h.click('[data-upload]');h.wait_for_timeout(800)
    h.click('#newTrip');h.fill('#tName','Skitrip Alpen');h.fill('#tStart','2027-02-10');h.fill('#tEnd','2027-02-14');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Mia'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('#setBtn');h.wait_for_timeout(200);h.fill('#tStart','2027-08-14');h.keyboard.press('Escape');h.wait_for_timeout(600);h.click('#cfOk');h.wait_for_timeout(400)
    print('host trips',trips(h))
    uA=share(h,'Lofoten');print('link A',uA);h.click('#sNo')
    h.locator('#shareDlg .box').screenshot(path=O+'k_share.png') if False else None
    uB=share(h,'Skitrip');print('link B',uB);h.locator('#shareDlg .box').screenshot(path=O+'k_share.png');h.click('#sNo')
    # crew Jonas opens A
    j=b.new_context(viewport={'width':390,'height':860}).new_page();setup(j,'J');j.goto(uA);j.wait_for_timeout(2200)
    if j.is_visible('#nNames'):j.locator('#nNames button').first.click();j.wait_for_timeout(300)
    if j.is_visible('#avNo'):j.click('#avNo');j.wait_for_timeout(300)
    print('jonas title',j.inner_text('#title'),'| trips',trips(j),'| denied',j.evaluate('window.__denied'))
    # jonas opens B too
    j.goto(uB);j.wait_for_timeout(2200);print('jonas after B',j.inner_text('#title'),'| trips',trips(j))
    # Lena with old link without key
    l=b.new_context(viewport={'width':390,'height':860}).new_page();setup(l,'L');l.goto(uA.split('&k=')[0]);l.wait_for_timeout(2200)
    print('old link banner',l.inner_text('#banner').replace('\n',' | ')[:200],'| trips',trips(l))
    l.goto(uA.replace(uA[-5:],'XXXXX'));l.wait_for_timeout(2000);print('wrong key',l.inner_text('#banner').replace('\n',' | ')[-120:],'| trips',trips(l))
    # host regenerates A
    share(h,'Lofoten');h.click('#newKey');h.wait_for_timeout(600);print('dlg',h.is_visible('#keyDlg'),'btn disabled',h.is_disabled('#kyOk'),h.inner_text('#kyWho'))
    h.fill('#kyIn','zuruecksetzen');print('only text ->disabled',h.is_disabled('#kyOk'));h.keyboard.press('Escape');h.wait_for_timeout(200);print('esc closes key only',h.is_visible('#keyDlg'),h.is_visible('#shareDlg'))
    h.click('#newKey');h.wait_for_timeout(500);h.check('#kyChk');print('only chk ->disabled',h.is_disabled('#kyOk'));h.fill('#kyIn','Zurücksetzen');h.wait_for_timeout(100)
    h.locator('#keyDlg .box').screenshot(path=O+'k_confirm.png');h.click('#kyOk');h.wait_for_timeout(1500);uA2=h.input_value('#shareUrl');print('new link differs',uA2!=uA,uA2[-12:]);h.click('#sNo')
    j.wait_for_timeout(2500);print('jonas after regen trips',trips(j))
    j.goto(uA);j.wait_for_timeout(2000);print('jonas old A',j.inner_text('#banner').replace('\n',' | ')[:150])
    j.goto(uA2);j.wait_for_timeout(2000);print('jonas new A',trips(j))
    # cohost Robin on Skitrip only
    share(h,'Skitrip');h.click('#sNo');h.click('[data-tab="crew"]');h.wait_for_timeout(300)
    h.select_option('#coN','Robin');h.fill('#coM','robin@example.com');h.click('#coForm .ok');h.wait_for_timeout(800)
    print('coidx',{k:v for k,v in DB.items() if k.startswith('coidx')})
    r=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(r,'R');r.goto(B+'host.html');r.wait_for_timeout(1200)
    r.click('#liMode');r.fill('#liMail','robin@example.com');r.fill('#liPw','robinpass1');r.fill('#liPw2','robinpass1');r.click('#liOk');r.wait_for_timeout(800)
    r.evaluate("window.__verify('robin@example.com')");r.click('#vrDone');r.wait_for_timeout(1500)
    if r.is_visible('#liMail'):login(r,'robin@example.com','robinpass1')
    r.wait_for_timeout(1500);print('robin trips',trips(r),'denied',r.evaluate('window.__denied'))
    r.locator('.hh,.trip').first.click();r.wait_for_timeout(800);r.click('#shareBtn');r.wait_for_timeout(800);print('robin share has key','&k=' in r.input_value('#shareUrl'));r.click('#sNo')
    # host deletes trip B -> secret gone
    b.close()
print(errs);srv.shutdown()
