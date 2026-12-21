import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8803);B='http://127.0.0.1:8803/';errs=[];O=os.environ.get('OUT','out')+'/'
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
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1500);h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(600)
    h.click('[data-tab="route"]');h.locator('[data-leg]').first.click();h.wait_for_timeout(200)
    h.fill('#lgNum','ICE 380');h.fill('#lgPrice','39,90');h.fill('#lgNeed','Sitzplatzreservierung');h.fill('#lgNeedP','4,90');h.locator('#legDlg .box').screenshot(path=O+'price_dlg.png');h.click('#legForm .ok');h.wait_for_timeout(400)
    h.locator('[data-leg]').nth(3).click();h.wait_for_timeout(200);h.fill('#lgPrice','abc');h.click('#legForm .ok');h.wait_for_timeout(200);print('err',h.inner_text('#lgErr'));h.fill('#lgPrice','1.250,50');h.select_option('#lgPCur','SEK');h.click('#legForm .ok');h.wait_for_timeout(400)
    h.locator('#tl [data-go]').nth(1).click();h.wait_for_timeout(400);h.click('#sheet [data-edit]');h.wait_for_timeout(300);h.fill('#fNeed','Hostel');h.fill('#fNeedP','35');h.fill('#fArr','2027-08-15');h.fill('#fDep','2027-08-16');h.click('#form .ok');h.wait_for_timeout(500)
    print('fares',[x.inner_text() for x in h.locator('#tl .fare').all()],'needs',[x.inner_text() for x in h.locator('#tl .need').all()])
    print('costs',h.inner_text('#tl .costs').replace('\n',' | '))
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400)
    f.click('[data-tab="route"]');f.wait_for_timeout(400);print('crew costs',f.inner_text('#tl .costs').replace('\n',' | '))
    f.locator('#tl li.leg').first.screenshot(path=O+'price_leg.png');f.locator('#tl .costs').screenshot(path=O+'price_sum.png')
    b.close()
print(errs);srv.shutdown()
