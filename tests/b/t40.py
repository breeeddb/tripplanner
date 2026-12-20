import os,sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8828);B='http://127.0.0.1:8828/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vw in [(390,844),(1280,850)]:
        h=b.new_context(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=2,is_mobile=vw[0]<500,has_touch=vw[0]<500).new_page();setup(h)
        h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
        (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(800)
        vis=lambda:(h.is_visible('#sty'),h.is_visible('#tPoi'),h.is_visible('#lyrBtn'))
        print(vw,'zu: sty,tog,btn',vis())
        mb=h.locator('#map').bounding_box();h.screenshot(path=O+'lyr_%d_zu.png'%vw[0],clip={'x':0,'y':mb['y'],'width':vw[0],'height':min(mb['height'],vw[1]-mb['y'])})
        if vw[0]<500:
            h.click('#lyrBtn');h.wait_for_timeout(300);print(' auf',vis(),h.inner_text('#lyrBtn'))
            h.screenshot(path=O+'lyr_%d_auf.png'%vw[0],clip={'x':0,'y':mb['y'],'width':vw[0],'height':min(mb['height'],vw[1]-mb['y'])})
            h.locator('#sty button').nth(1).click();h.wait_for_timeout(300);print(' nach Stilwahl noch offen',h.is_visible('#sty'))
            h.uncheck('#tDir') if h.is_checked('#tDir') else h.check('#tDir');h.wait_for_timeout(200)
            h.mouse.click(mb['x']+mb['width']/2,mb['y']+120);h.wait_for_timeout(300);print(' nach Kartenklick',vis(),h.inner_text('#lyrBtn'))
            h.click('#fsBtn');h.wait_for_timeout(500);h.screenshot(path=O+'lyr_fs.png');print(' vollbild btn',h.is_visible('#lyrBtn'))
        h.context.close()
    b.close()
print(errs);srv.shutdown()
