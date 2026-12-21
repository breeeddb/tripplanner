import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8811);B='http://127.0.0.1:8811/';errs=[];O=os.environ.get('OUT','out')+'/'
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
item=lambda pg,t:pg.locator('#pList li',has_text=t).first
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)")
    h.fill('#pText','Ohrenstöpsel');h.select_option('#pCat','Übernachtung');h.click('#pWho [data-w="~"]');h.locator('#pAdd').screenshot(path=O+'opt_form.png');h.click('#pAddBtn');h.wait_for_timeout(300)
    h.fill('#pText','Schlafsack');h.select_option('#pCat','Übernachtung');h.click('#pAddBtn');h.wait_for_timeout(300)
    print('host row',item(h,'Ohrenstöpsel').inner_text().replace('\n',' | '),'| open hint',repr(h.inner_text('#pOpenHint')),'| count',h.inner_text('#packCount'))
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=1');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400)
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.wait_for_timeout(300);print('crew count before',f.inner_text('#packCount'),'| row',item(f,'Ohrenstöpsel').inner_text().replace('\n',' | '))
    item(f,'Ohrenstöpsel').locator('[data-opt]').click();f.wait_for_timeout(800)
    print('crew count after',f.inner_text('#packCount'),'| host row',item(h,'Ohrenstöpsel').inner_text().replace('\n',' | '),'| db',[v.get('whos') for k,v in DB.items() if '/pack/' in k and v.get('text')=='Ohrenstöpsel'])
    f.evaluate("document.getElementById('pList').scrollIntoView()");f.screenshot(path=O+'opt_crew.png')
    item(f,'Ohrenstöpsel').locator('[data-optx]').click();f.wait_for_timeout(800);print('after undo',item(h,'Ohrenstöpsel').inner_text().replace('\n',' | '))
    h.click('#pExp');h.wait_for_timeout(300);print('export',[l for l in h.inner_text('#expDoc').split('\n') if 'Ohren' in l])
    b.close()
print(errs);srv.shutdown()
