import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8813);B='http://127.0.0.1:8813/';errs=[];O=os.environ.get('OUT','out')+'/'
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
item=lambda pg,t:pg.locator('#pList li, #pPrio li',has_text=t).first
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)")
    h.fill('#pText','Trinkflasche');h.fill('#pNote','mind. 1 Liter, am besten faltbar');h.select_option('#pCat','Ausrüstung');h.click('#pAddBtn');h.wait_for_timeout(300)
    h.fill('#pText','Reisepass');h.fill('#pNote','muss bis mind. Okt. 2027 gültig sein');h.select_option('#pCat','Dokumente');h.check('#pIsPrio');h.click('#pAddBtn');h.wait_for_timeout(300)
    h.fill('#pText','Badelatschen');h.select_option('#pCat','Kleidung');h.click('#pAddBtn');h.wait_for_timeout(300)
    print('row',item(h,'Trinkflasche').inner_text().replace('\n',' | '),'| db note',[(v.get('text'),v.get('note','<kein Feld>')) for k,v in DB.items() if '/pack/' in k])
    item(h,'Badelatschen').locator('[data-pedit]').click();h.wait_for_timeout(200);h.fill('#peNote','gibt’s auch vor Ort für 5 €');h.click('#peForm .ok');h.wait_for_timeout(400)
    print('edited',item(h,'Badelatschen').inner_text().replace('\n',' | '))
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=1');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400)
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.wait_for_timeout(300);f.evaluate("document.getElementById('pPrio').scrollIntoView()");f.screenshot(path=O+'note_crew.png');f.evaluate("document.getElementById('pList').scrollIntoView()");f.screenshot(path=O+'note_crew2.png')
    h.click('#pExp');h.wait_for_timeout(300);print('export',h.inner_text('#expDoc').replace('\n',' | ')[:300])
    h.context.grant_permissions(['clipboard-read','clipboard-write']);h.click('#expCopy');h.wait_for_timeout(300);print('text',h.evaluate('navigator.clipboard.readText()'))
    b.close()
print(errs);srv.shutdown()
