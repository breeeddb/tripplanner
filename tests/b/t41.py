import os,sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8829);B='http://127.0.0.1:8829/';errs=[];O=os.environ.get('OUT','out')+'/'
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
bad=[]
def chk(h,tag):
    if not h.evaluate("document.getElementById('stylesBox').classList.contains('open')"):
        h.wait_for_timeout(400);vis=h.locator('#legend').is_visible();print(tag,'zu: Symbole sichtbar',vis)
        if vis:bad.append((tag,'zu sichtbar'))
        h.click('#lyrBtn');h.wait_for_timeout(300)
    inside=h.evaluate("!!document.querySelector('#stylesBox #legend')");h.click('#legend summary');h.wait_for_timeout(300)
    m=h.locator('#map').bounding_box();bx=h.locator('#lyrMenu').bounding_box();btn=h.locator('#lyrBtn').bounding_box()
    ok=inside and bx['y']>=m['y']-1 and btn['y']+btn['height']<=m['y']+m['height']+1 and bx['y']+bx['height']<=btn['y']
    print(tag,'Symbole im Feld',inside,'| Feld in der Karte + Knopf sichtbar',ok)
    if not ok:bad.append((tag,bx,m))
    h.click('#legend summary');h.wait_for_timeout(100)
    if h.evaluate("matchMedia('(max-width:820px),(max-height:560px)').matches"):h.click('#lyrBtn');h.wait_for_timeout(200)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vw,touch in [((390,844),True),((360,740),True),((844,390),True),((1280,850),False)]:
        h=b.new_context(viewport={'width':vw[0],'height':vw[1]},is_mobile=touch,has_touch=touch,device_scale_factor=2).new_page();setup(h)
        h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
        (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(900)
        chk(h,str(vw));h.click('#fsBtn');h.wait_for_timeout(600);chk(h,str(vw)+' vollbild')
        if vw[0]==390:h.screenshot(path=O+'legend_fs.png')
        h.click('#fsBtn');h.wait_for_timeout(400)
        h.context.close()
    b.close()
print(errs if not bad else ['Überlappung',bad]);srv.shutdown()
