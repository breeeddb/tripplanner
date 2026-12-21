import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8801);B='http://127.0.0.1:8801/';errs=[]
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
def item(pg,t):return pg.locator('#pList li',has_text=t).first
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)")
    h.fill('#pText','Gaskocher');h.click('#pWho [data-w="?"]');h.click('#pAddBtn');h.wait_for_timeout(300)
    h.fill('#pText','Zelt');h.click('#pQty [data-q="1"]');h.click('#pQty [data-q="1"]');h.click('#pWho [data-w="Jonas"]');h.click('#pWho [data-cm="Jonas"]');h.click('#pWho [data-cm="Jonas"]');h.click('#pAddBtn');h.wait_for_timeout(300)
    h.click('#pWho [data-w="Jonas"]') if False else None
    print('zelt host',item(h,'Zelt').inner_text().replace('\n',' | '))
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400)
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.wait_for_timeout(300)
    print('crew buttons',[x.inner_text() for x in f.locator('.claim,.unclaim').all()])
    item(f,'Gaskocher').locator('[data-claim]').click();f.wait_for_timeout(800)
    print('crew gaskocher',item(f,'Gaskocher').inner_text().replace('\n',' | '),'| host',item(h,'Gaskocher').inner_text().replace('\n',' | '))
    item(f,'Zelt').locator('[data-cqty]').click();f.wait_for_timeout(300);print('dlg',f.inner_text('#cqP'),'|',f.inner_text('#cqOk'),f.inner_text('#cqMax'),'out visible',f.is_visible('#cqOut'))
    f.locator('#cqDlg .box').screenshot(path=os.environ.get('OUT','out')+'/cq.png');f.click('#cqOk');f.wait_for_timeout(800)
    print('zelt host after 1',item(h,'Zelt').inner_text().replace('\n',' | '))
    print('crew btn',item(f,'Zelt').locator('.clm button').first.inner_text())
    item(f,'Zelt').locator('[data-cqty]').click();f.wait_for_timeout(200);f.click('#cqPlus');print('max reached',f.is_disabled('#cqPlus'),f.inner_text('#cqNum'));f.click('#cqOk');f.wait_for_timeout(800)
    print('zelt host after 2',item(h,'Zelt').inner_text().replace('\n',' | '),'db',[(v.get('whos'),v.get('cnt')) for k,v in DB.items() if '/pack/' in k and v.get('text')=='Zelt'])
    item(f,'Zelt').locator('[data-cqty]').click();f.wait_for_timeout(200);f.click('#cqOut');f.wait_for_timeout(800)
    print('zelt host after out',item(h,'Zelt').inner_text().replace('\n',' | '))
    f.evaluate("document.getElementById('pList').scrollIntoView()");f.screenshot(path=os.environ.get('OUT','out')+'/claim.png')
    item(f,'Gaskocher').locator('[data-unclaim]').click();f.wait_for_timeout(800)
    print('after unclaim host',item(h,'Gaskocher').inner_text().replace('\n',' | '),'hint',h.inner_text('#pOpenHint').replace('\n',' ')[:60])
    b.close()
print(errs);srv.shutdown()
