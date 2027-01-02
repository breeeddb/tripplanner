import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8798);B='http://127.0.0.1:8798/';errs=[];O=os.environ.get('OUT','out')+'/'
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
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H');h.on('dialog',lambda d:d.accept())
    h.goto(B+'host.html');h.wait_for_timeout(1200)
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1500)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    # leg need
    h.click('[data-tab="route"]');h.locator('[data-leg]').first.click();h.wait_for_timeout(200);h.fill('#lgNum','ICE 380');h.fill('#lgNeed','Sitzplatzreservierung');h.click('#legForm .ok');h.wait_for_timeout(400)
    # stop need via edit form
    h.locator('#tl [data-go]').nth(1).click();h.wait_for_timeout(400);h.click('#sheet [data-edit]');h.wait_for_timeout(300);print('need field visible',h.is_visible('#fNeed'));h.fill('#fNeed','Hostel vorher buchen, Bargeld');h.fill('#fArr','2027-08-15');h.fill('#fDep','2027-08-16');h.click('#form .ok');h.wait_for_timeout(500)
    print('host list needs',[x.inner_text() for x in h.locator('#tl .need').all()])
    # notes with categories
    h.click('[data-tab="notes"]')
    for t,c,x in [('Fähre Bodø','Tickets & Buchungen','Abfahrt 15:00'),('Hostel Svolvær','Unterkunft','Check-in ab 16 Uhr'),('Notruf','Wichtig','- 112'),('Interrail-Pass','Tickets & Buchungen','Global Pass 15 Tage'),('Allgemeines','','Sonnencreme nicht vergessen')]:
        h.fill('#nTitle',t);h.select_option('#nCat',c);h.fill('#nText',x);h.click('#nAdd .ok');h.wait_for_timeout(300)
    print('groups',[x.inner_text().replace('\n',' ') for x in h.locator('#nList .nh').all()],'filters',h.inner_text('#nFil').replace('\n',' '))
    print('ords before',[(v.get('title'),v.get('ord')) for k,v in DB.items() if '/comments/' in k and v.get('t')=='#note'])
    btn=h.locator('#nList .note',has_text='Interrail-Pass').locator('[data-nup]');print('btn disabled',btn.is_disabled());btn.click();h.wait_for_timeout(800)
    print('ords after',[(v.get('title'),v.get('ord')) for k,v in DB.items() if '/comments/' in k and v.get('t')=='#note'])
    print('tickets order',h.inner_text('#nList').replace('\n',' | ')[:400])
    h.click('[data-nf="Unterkunft"]');h.wait_for_timeout(200);print('filtered',h.locator('#nList .note').count());h.click('[data-nf="all"]')
    print('tab badges',h.inner_text('#tabs').replace('\n',' '))
    h.evaluate("document.getElementById('vNotes').scrollIntoView()");h.screenshot(path=O+'nc_host.png')
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    # crew
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(500)
    print('todobar',f.is_visible('#todoBar'),f.inner_text('#todoBar'))
    f.click('#todoBar');f.wait_for_timeout(300);print('todos',[x.inner_text().split('\n')[1] for x in f.locator('#tdList .tdi').all()])
    f.screenshot(path=O+'td1.png');f.locator('#todoDlg .dsx').click()
    # host sends ping to Robin
    h.click('[data-tab="crew"]');h.click('#remindBtn');h.wait_for_timeout(200);h.click('#rmWho [data-rw="Robin"]');h.check('#rmKinds input[value="notes"]');h.fill('#rmText','Bitte bis Sonntag alles durchsehen');h.locator('#remDlg').screenshot(path=O+'rem.png');h.click('#remForm .ok');h.wait_for_timeout(1000)
    print('host pings',h.inner_text('#pingList').replace('\n',' | '))
    f.wait_for_timeout(500);print('crew bar after ping',f.inner_text('#todoBar'))
    f.click('#todoBar');f.wait_for_timeout(300);print('first todo',f.locator('#tdList .tdi').first.inner_text().replace('\n',' | '))
    f.screenshot(path=O+'td2.png')
    f.click('[data-tdack]');f.wait_for_timeout(1000);print('host after ack',h.inner_text('#pingList').replace('\n',' | '))
    f.click('[data-tdgo="notes"] >> nth=0');f.wait_for_timeout(300);print('crew tab now',f.inner_text('#tabs .on'))
    # crew sees needs
    f.click('[data-tab="route"]');f.wait_for_timeout(300);print('crew needs',[x.inner_text() for x in f.locator('#tl .need').all()],'need input hidden for crew edit n/a')
    f.evaluate("document.getElementById('tl').scrollIntoView()");f.screenshot(path=O+'need_crew.png')
    f.locator('#tabs').screenshot(path=O+'tabs2.png')
    b.close()
print(errs);srv.shutdown()
