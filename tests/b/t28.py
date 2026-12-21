import os
import sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8816);B='http://127.0.0.1:8816/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':850},device_scale_factor=2).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1200)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-17');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(600)
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.wait_for_timeout(300);h.locator('#tabs').screenshot(path=O+'tabs_desk.png')
    h.evaluate("document.documentElement.style.colorScheme='dark'");h.wait_for_timeout(200);h.locator('#tabs').screenshot(path=O+'tabs_dark.png');h.evaluate("document.documentElement.style.colorScheme=''")
    # wide panel
    h.evaluate("document.querySelector('.app').style.gridTemplateColumns='760px 1fr'");h.wait_for_timeout(300);h.locator('#tabs').screenshot(path=O+'tabs_wide.png')
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    m=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True).new_page();setup(m,'M');m.goto(url);m.wait_for_timeout(2200)
    if m.is_visible('#nameDlg'):
        m.locator('#nNames button').first.click();m.wait_for_timeout(300)
        if m.is_visible('#avNo'):m.click('#avNo')
    m.wait_for_timeout(400);m.locator('#tabs').screenshot(path=O+'tabs_mobile.png')
    print('tab heights',m.evaluate("[...document.querySelectorAll('#tabs button')].filter(b=>!b.hidden).map(b=>Math.round(b.getBoundingClientRect().width)+'x'+Math.round(b.getBoundingClientRect().height))"))
    m.click('#fsBtn');m.wait_for_timeout(600);print('bar2 top',m.evaluate("getComputedStyle(document.querySelector('.bar2')).top"));m.screenshot(path=O+'fs_mobile.png')
    b.close()
print(errs);srv.shutdown()
