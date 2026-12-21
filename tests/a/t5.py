import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8792);B='http://127.0.0.1:8792/';errs=[]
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
    h.goto(B+'host.html');h.wait_for_timeout(1200)
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten 2027');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas|Lena'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.fill('#pText','Zelt')
    h.click('#pQty [data-q="1"]');print('qty',h.inner_text('#pQty b'))
    h.click('#pWho [data-w="Robin"]');print('robin',h.inner_text('#pWho .wdist'))
    h.click('#pWho [data-w="Jonas"]');print('robin+jonas',h.inner_text('#pWho .wdist').replace('\n',' | '))
    h.click('#pQty [data-q="1"]');print('qty3',h.inner_text('#pWho .wdist .sum'))
    h.click('#pWho [data-cp="Robin"]');print('robin+1',h.inner_text('#pWho .wdist .sum'))
    h.locator('#pAdd').screenshot(path=os.environ.get('OUT','out')+'/q_add.png')
    h.click('#pQty [data-q="1"]');h.click('#pAddBtn');h.wait_for_timeout(800)
    li=h.locator('#pList li',has_text='Zelt');print('row',li.inner_text().replace('\n',' | '));print('hint',h.inner_text('#pOpenHint').replace('\n',' | ')[:120])
    print('db',[v for k,v in DB.items() if '/pack/' in k][0])
    li.locator('[data-pedit]').click();h.wait_for_timeout(200);print('edit qty',h.inner_text('#peQty b'),h.inner_text('#peWho .wdist .sum'))
    h.click('#peWho [data-split]');print('split',h.inner_text('#peWho .wdist').replace('\n',' | '))
    h.click('#peWho [data-w="Lena"]');h.click('#peWho [data-split]');print('split3',h.inner_text('#peWho .wdist').replace('\n',' | '))
    h.click('#peForm .ok');h.wait_for_timeout(800);print('peErr',h.inner_text('#peErr'),errs);print('row2',h.locator('#pList li',has_text='Zelt').inner_text().replace('\n',' | '),'hint',repr(h.inner_text('#pOpenHint')))
    h.fill('#pText','Schlafsack');h.click('#pQty [data-q="1"]');h.click('#pAddBtn');h.wait_for_timeout(500);print('alle',h.locator('#pList li',has_text='Schlafsack').inner_text().replace('\n',' | '))
    h.fill('#pText','Gaskartusche');h.click('#pQty [data-q="1"]');h.click('#pQty [data-q="1"]');h.click('#pWho [data-w="?"]');h.click('#pAddBtn');h.wait_for_timeout(500);print('offen',h.locator('#pList li',has_text='Gaskartusche').inner_text().replace('\n',' | '))
    h.evaluate("document.getElementById('vPack').scrollIntoView()");h.screenshot(path=os.environ.get('OUT','out')+'/q_list.png')
    b.close()
print(errs);srv.shutdown()
