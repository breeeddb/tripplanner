import os,sys
sys.path.insert(0,'.')
# Aktualisieren: Ladeansicht überdeckt das Neuladen und verschwindet, sobald die Trips da sind
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8864);B='http://127.0.0.1:8864/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1200,'height':800}).new_page();h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);ok('normales Öffnen ohne Ladeansicht',not h.is_visible('#rfx'));h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(800)
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    LOG="""new MutationObserver(()=>{const e=document.getElementById('rfx');if(e&&!window.__r){window.__r=[getComputedStyle(e).display,document.documentElement.className,document.documentElement.style.getPropertyValue('--rd')]}
      if(document.documentElement.classList.contains('rfo')&&!window.__o)window.__o=document.querySelectorAll('.trip').length}).observe(document,{subtree:true,childList:true,attributes:true})"""
    for w,rm in((390,'no-preference'),(1200,'no-preference'),(390,'reduce')):
        c=b.new_context(viewport={'width':w,'height':800},is_mobile=w<800,has_touch=w<800,reduced_motion=rm).new_page();c.on('pageerror',lambda e:bad.append(str(e)[:250]));c.route('**/*',rt);c.add_init_script(LOG);c.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');c.wait_for_timeout(1500);c.evaluate("X(\"setMe('Pauline');showTrips()\")");c.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");c.wait_for_timeout(400);print(w,rm)
        with c.expect_navigation(timeout=15000):
            c.click('#rfBtn',no_wait_after=True)
            if rm!='reduce':
                c.wait_for_timeout(560);ok('bedeckt vor dem Neuladen die ganze Seite',c.evaluate("[[2,2],[innerWidth-3,2],[2,innerHeight-3],[innerWidth-3,innerHeight-3]].every(p=>{const e=document.elementFromPoint(...p);return e&&e.id==='rfx'})"));c.screenshot(path=O+f'laden_{w}.png')
        c.wait_for_function("window.__o!==undefined",timeout=12000);r=c.evaluate("[window.__r,window.__o]")
        ok('steht nach dem Neuladen sofort wieder da',r[0][0]=='grid' and 'rfl' in r[0][1] and -30000<float(r[0][2][:-2])<0,r);ok('geht erst weg, wenn die Trips da sind',r[1]>=1,r);c.wait_for_timeout(700)
        ok('danach ganz weg, Übersicht offen',not c.is_visible('#rfx') and c.evaluate("X('view')")=='trips' and c.evaluate("sessionStorage.getItem('nordwaerts-rf')") is None and not c.evaluate("document.documentElement.className"))
        c.reload();c.wait_for_timeout(300);ok('normales Neuladen ohne Ladeansicht',not c.is_visible('#rfx'));c.context.close()
    # Datenbank antwortet nicht: spätestens nach gut 9 Sekunden ist die Seite wieder frei
    c=b.new_context(viewport={'width':390,'height':800}).new_page();c.route('**/*',lambda r:r.abort() if 'mock' in r.request.url or 'gstatic' in r.request.url else rt(r));c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;sessionStorage.setItem('nordwaerts-rf',Date.now()-1000)}");c.goto(B+'index.html');c.wait_for_timeout(200);an=c.is_visible('#rfx');c.wait_for_timeout(10200);ok('ohne Datenbank bleibt die Seite nicht verdeckt',an and not c.is_visible('#rfx'),an)
    b.close()
print(bad);srv.shutdown()
