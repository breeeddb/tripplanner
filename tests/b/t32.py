import os
import sys,json
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8820);B='http://127.0.0.1:8820/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
PL={'münchen':('München Hbf',48.1402,11.5586),'nürnberg':('Nürnberg Hbf',49.4456,11.0825),'köln':('Köln Hbf',50.9430,6.9589),'berlin':('Berlin Hbf',52.5251,13.3694)}
def photon(r):
    from urllib.parse import urlparse,parse_qs
    q=parse_qs(urlparse(r.request.url).query).get('q',[''])[0].lower()
    f=[{'type':'Feature','properties':{'name':v[0],'osm_value':'station','country':'Deutschland'},'geometry':{'type':'Point','coordinates':[v[2],v[1]]}} for k,v in PL.items() if k.startswith(q[:4])]
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':f}))
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'photon.komoot.io/api' in u:return photon(r)
        if 'photon.komoot.io/reverse' in u:return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'properties':{'name':'Lübeck Hbf','city':'Lübeck','country':'Deutschland'}}]}))
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
def login(pg,m,pw):pg.fill('#liMail',m);pg.fill('#liPw',pw);pg.click('#liOk');pg.wait_for_timeout(1500)
def crew(b,url,name,vw=390):
    f=b.new_context(viewport={'width':vw,'height':860},device_scale_factor=2).new_page();setup(f,'C-'+name);f.goto(url);f.wait_for_timeout(1800)
    f.locator('#nNames button',has_text=name).click();f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400);return f
def addst(pg,q):
    pg.fill('#brQ',q);pg.wait_for_timeout(700);pg.locator('#brRes [data-bhit]').first.click();pg.wait_for_timeout(200)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vw in [(1280,900),(390,844)]:
        h=b.new_context(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=2).new_page();setup(h,'H')
        h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim')
        if h.locator('[data-upload]').count():h.click('[data-upload]');h.wait_for_timeout(800)
        h.click('.trip');h.wait_for_timeout(1200)
        h.click('[data-tab="route"]');h.wait_for_timeout(300)
        if h.locator('#brOn').count() and not h.is_checked('#brOn'):h.check('#brOn');h.wait_for_timeout(400)
        h.click('[data-bnew="in"]');h.wait_for_timeout(300);h.click('#brMap');h.wait_for_timeout(500)
        h.screenshot(path=O+'pick_mob_%d.png'%vw[0]);print(h.locator('#map').bounding_box());print(vw,'dialog hidden',not h.is_visible('#brDlg'),'bar',h.is_visible('#bpickBar'))
        mb=h.locator('#map').bounding_box();h.mouse.click(mb['x']+mb['width']*.5,mb['y']+min(mb['height']*.5,250));h.wait_for_timeout(800)
        print(' back',h.is_visible('#brDlg'),'items',h.locator('#brList li .nm').all_inner_texts()[:2])
        addst(h,'München');h.locator('[data-brole="1"]').select_option('stay');h.wait_for_timeout(200)
        h.locator('[data-brole="0"]').select_option('transfer') if False else None
        h.locator('#brWho button').first.click();h.locator('#brDlg .box').screenshot(path=O+'br_pick_%d.png'%vw[0])
        h.click('#brOk');h.wait_for_timeout(600)
        print(' roles db',sorted((v['name'],v['role']) for k,v in DB.items() if '/stops/' in k and v.get('br')))
        h.context.close()
    b.close()
print(errs);srv.shutdown()
