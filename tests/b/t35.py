import os,sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8823);B='http://127.0.0.1:8823/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
def nm(pg,name):
    for _ in range(15):
        if pg.is_visible('#nameDlg'):
            if pg.locator('#nNames button',has_text=name).count():pg.locator('#nNames button',has_text=name).click()
            else:pg.fill('#nIn',name);pg.click('#nameForm .ok')
            pg.wait_for_timeout(300)
            if pg.is_visible('#avNo'):pg.click('#avNo')
            return
        pg.wait_for_timeout(200)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_page(viewport={'width':1280,'height':850});setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(800)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(500)
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    print('manifest host',h.evaluate("document.querySelector('link[rel=manifest]').getAttribute('href')"))
    # Crew im Safari-Browser (iPhone): Link öffnen, dann „Als App installieren“
    ctx=b.new_context(viewport={'width':390,'height':844},user_agent=IOS,is_mobile=True,has_touch=True,permissions=['clipboard-read','clipboard-write'])
    c=ctx.new_page();setup(c,'C');c.goto(url);c.wait_for_timeout(2000);nm(c,'Jonas');c.wait_for_timeout(400)
    c.click('#allTrips');c.wait_for_timeout(400)
    print('install btn',c.is_visible('#installBtn'),'paste btn',c.is_visible('#pasteInv'),'manifest',c.evaluate("document.querySelector('link[rel=manifest]').getAttribute('href')"))
    c.click('#installBtn');c.wait_for_timeout(500);print('dlg',c.inner_text('#apBody').replace('\n',' | ')[:260])
    clip=c.evaluate("navigator.clipboard.readText()");print('clipboard ok','&k=' in clip and 'trip=' in clip)
    c.locator('#appDlg .box').screenshot(path=O+'app_ios.png');c.click('#apOk')
    # „App“ = frischer Speicher: Link einfügen
    ctx2=b.new_context(viewport={'width':390,'height':844},user_agent=IOS,is_mobile=True,has_touch=True)
    a=ctx2.new_page();setup(a,'A');a.goto(B+'index.html?app=1');a.wait_for_timeout(2000)
    print('app: trips before',a.locator('.trip').count(),'paste visible',a.is_visible('#pasteInv'))
    a.click('#pasteInv');a.fill('#ivIn','Hier der Link: '+clip+' viel Spaß');a.locator('#invDlg .box').screenshot(path=O+'app_paste.png');a.click('#invForm .ok');a.wait_for_timeout(2500);nm(a,'Jonas')
    a.wait_for_timeout(500);print('app: title',a.inner_text('#title'))
    a.fill('#ivIn','x') if a.is_visible('#ivIn') else None
    # falscher Text
    a.click('#allTrips');a.wait_for_timeout(300);a.click('#pasteInv');a.fill('#ivIn','hallo');a.click('#invForm .ok');a.wait_for_timeout(300);print('bad paste err',a.inner_text('#ivErr')[:60])
    b.close()
print(errs);srv.shutdown()
