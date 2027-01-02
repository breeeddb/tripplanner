import os
import sys
sys.path.insert(0,'.')
from fragen import ja
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8810);B='http://127.0.0.1:8810/';errs=[];O=os.environ.get('OUT','out')+'/'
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
def login(pg,m,pw):pg.fill('#liMail',m);pg.fill('#liPw',pw);pg.click('#liOk');pg.wait_for_timeout(1500)
def crew(b,url,name,vw=390):
    f=b.new_context(viewport={'width':vw,'height':860}).new_page();setup(f,'C-'+name);f.goto(url);f.wait_for_timeout(1800)
    f.locator('#nNames button',has_text=name).click();f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400);return f
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim')
    h.click('[data-upload]');h.wait_for_timeout(800);h.locator('.hh,.trip').first.click();h.wait_for_timeout(1500)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas|Lena'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(600)
    # enable vote on stop 3
    h.click('[data-tab="route"]');h.locator('#tl [data-go]').nth(2).click();h.wait_for_timeout(400);h.check('#sheet [data-vtoggle]');h.wait_for_timeout(400)
    stopname=h.locator('#sheet h2').inner_text();print('vote stop',stopname,'| list vbar',h.locator('#tl .vbar').count())
    h.keyboard.press('Escape')
    # poll
    h.click('[data-tab="crew"]');h.click('[data-pnew]');h.fill('#poQ','Wohin am Dienstag?');h.locator('#poOpts input').nth(0).fill('Reinebringen');h.locator('#poOpts input').nth(1).fill('Kvalvika Beach');h.fill('#poDay','2027-08-17');h.click('#pollForm .ok');h.wait_for_timeout(400)
    print('host poll',h.inner_text('#pollBox').replace('\n',' | ')[:200])
    # tasks
    h.click('[data-tab="crew"]');h.fill('#tkT','Fähre Bodø buchen');h.click('#tkForm .ok');h.wait_for_timeout(300)
    h.fill('#tkT','Hostel Å bezahlen');h.select_option('#tkW','Jonas');h.uncheck('#tkO');h.click('#tkForm .ok');h.wait_for_timeout(300)
    h.check('#budOn');h.wait_for_timeout(300)
    # cohost
    h.select_option('#coN','Robin');h.fill('#coM','Robin@Example.com');h.select_option('#coD','d');h.fill('#coU','2027-09-01');h.click('#coForm .ok');h.wait_for_timeout(500)
    print('cohosts',h.inner_text('#coBox').replace('\n',' | ')[:200],'| db',[v.get('cohosts') for k,v in DB.items() if k.count('/')==1])
    h.locator('#vCrew').screenshot(path=O+'m_hostcrew.png')
    # note for reactions
    h.click('[data-tab="notes"]');h.fill('#nTitle','Treffpunkt');h.fill('#nText','Hamburg Hbf Gleis 7');h.click('#nAdd .ok');h.wait_for_timeout(300)
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    # crew Jonas
    j=crew(b,url,'Jonas')
    j.click('#todoBar');j.wait_for_timeout(300);print('jonas todos',[x.inner_text().split('\n')[1] for x in j.locator('#tdList .tdi').all()]);j.locator('#todoDlg .dsx').click()
    j.click('[data-tab="route"]');j.wait_for_timeout(300)
    j.locator('#tl .vbar .vb.up').first.click();j.wait_for_timeout(400);print('jonas voted',j.locator('#tl .vbar').first.inner_text().replace('\n',' '))
    j.click('[data-tab="crew"]');j.wait_for_timeout(300);j.locator('.popt').nth(1).click();j.wait_for_timeout(400);print('jonas poll',[x.inner_text().replace('\n',' ') for x in j.locator('.popt').all()])
    j.screenshot(path=O+'m_poll_crew.png')
    # idea
    j.click('[data-tab="route"]');j.wait_for_timeout(300);j.locator('#tl [data-go]',has_text=stopname).first.click();j.wait_for_timeout(400);j.click('#sheet [data-newidea]');j.wait_for_timeout(300);print('hint',j.inner_text('#hint')[:60])
    box=j.locator('#map').bounding_box();j.mouse.click(box['x']+box['width']*0.45,box['y']+box['height']*0.4);j.wait_for_timeout(800)
    j.fill('#fName','Nusfjord');j.click('#fOk');j.wait_for_timeout(800)
    print('sheet after idea',j.locator('#sheet h2').inner_text(),'| ideas',[x.inner_text().replace('\n',' ')[:50] for x in j.locator('#sheet .idea').all()])
    j.locator('#sheet').screenshot(path=O+'m_sheet_crew.png')
    j.keyboard.press('Escape')
    # task + budget + reaction
    j.click('[data-tab="crew"]');j.wait_for_timeout(300);print('jonas tasks',j.inner_text('#taskBox').replace('\n',' | ')[:220])
    j.click('[data-tkc]');j.wait_for_timeout(500)
    j.fill('#budV','600');j.click('#budSave');j.wait_for_timeout(600);print('jonas budget',j.inner_text('#budgetBox').replace('\n',' | ')[:160])
    j.locator('#vCrew').screenshot(path=O+'m_crew_crew.png')
    j.click('[data-tab="notes"]');j.click('#nList [data-rp]');j.locator('#nList .rpick [data-rx="❤️"]').click();j.wait_for_timeout(400);print('reacts',j.inner_text('#nList .reacts').replace('\n',' '))
    l=crew(b,url,'Lena');l.click('[data-tab="crew"]');l.fill('#budV','900');l.click('#budSave');l.wait_for_timeout(600)
    # host view
    h.wait_for_timeout(800);h.click('[data-tab="crew"]');h.wait_for_timeout(400);print('host budget',h.inner_text('#budgetBox .bcard').replace('\n',' | '),'| tasks',h.inner_text('#taskBox').replace('\n',' | ')[:200])
    h.click('[data-tab="route"]');h.locator('#tl [data-go]',has_text=stopname).first.click();h.wait_for_timeout(400)
    print('host sheet ideas',[x.inner_text().replace('\n',' ')[:60] for x in h.locator('#sheet .idea').all()])
    h.locator('#sheet').screenshot(path=O+'m_sheet_host.png')
    h.click('#sheet [data-takeidea]');h.wait_for_timeout(500);print('after take',h.locator('#tl [data-go]').nth(2).inner_text())
    print('host poll after',[x.inner_text().replace('\n',' ') for x in h.locator('.popt').all()])
    # cohost Robin
    r=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(r,'R');r.goto(B+'host.html');r.wait_for_timeout(1200)
    r.click('#liMode');r.fill('#liMail','robin@example.com');r.fill('#liPw','robinpass1');r.fill('#liPw2','robinpass1');r.click('#liOk');r.wait_for_timeout(800)
    print('verify dlg',r.is_visible('#verDlg'),r.inner_text('#vrP')[:70]);r.click('#vrDone');r.wait_for_timeout(300);print('not yet',r.inner_text('#vrErr'))
    r.evaluate("window.__verify('robin@example.com')");r.click('#vrDone');r.wait_for_timeout(1500)
    login(r,'robin@example.com','robinpass1');r.wait_for_timeout(800)
    print('robin trips',r.locator('.hh,.trip').count(),'newTrip hidden',not r.is_visible('#newTrip'))
    r.locator('.hh,.trip').first.click();r.wait_for_timeout(1200);r.click('[data-tab="crew"]');r.wait_for_timeout(300);print('robin coBox',r.inner_text('#coBox').replace('\n',' | '))
    r.click('#setBtn');r.wait_for_timeout(200);print('robin tDel hidden',not r.is_visible('#tDel'));r.keyboard.press('Escape')
    r.click('[data-tab="route"]');r.locator('[data-leg]').first.click();r.fill('#lgNum','ICE 999');r.click('#legForm .ok');r.wait_for_timeout(600)
    print('robin edit synced to host',h.locator('#tl .lnum').first.inner_text().replace('\n',' '))
    # remove cohost
    h.click('[data-tab="crew"]');h.click('#coBox [data-cox]');ja(h);h.wait_for_timeout(1200);print('robin trips after removal',r.locator('.hh,.trip').count(),r.inner_text('#vTrips')[:100].replace('\n',' '))
    b.close()
print(errs);srv.shutdown()
