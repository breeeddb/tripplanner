import os,sys
sys.path.insert(0,'.')
# App-Start: Ladebildschirm steht sofort da und geht erst weg, wenn alles geladen ist und nichts mehr springt
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8870);B='http://127.0.0.1:8870/';bad=[];O=os.environ.get('OUT','out')+'/'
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
# Datenbank wie im echten Leben: jede Sammlung kommt einzeln und verspätet
LANG=MOCK.replace("firestore:()=>({doc,collection:coll})","""firestore:()=>{const D={stops:500,comments:900,pack:1200,votes:300,polls:1500,tasks:700,meals:800,people:1900},W=c=>({...c,where:(...a)=>W(c.where(...a)),onSnapshot(cb,e){return c.onSnapshot(x=>setTimeout(()=>cb(x),c.__d||0),e)}});
  return{doc,collection:p=>{const c=coll(p);const d=D[p.split('/').pop()]||0;const mk=c=>({...c,where:(...a)=>mk(c.where(...a)),onSnapshot:(cb,e)=>c.onSnapshot(x=>setTimeout(()=>{if(window.__tot&&p.endsWith(window.__tot))return;cb(x);(window.__k=window.__k||{})[p]=performance.now()},d),e)});return mk(c)}}}""")
assert LANG!=MOCK
LOG="""window.__cls=[];new PerformanceObserver(l=>{for(const e of l.getEntries())window.__cls.push([e.startTime,e.value])}).observe({type:'layout-shift',buffered:true});
new MutationObserver(()=>{const H=document.documentElement,e=document.getElementById('rfx');if(e&&!window.__r)window.__r=[getComputedStyle(e).display,H.className,performance.now()];
  if(H.classList.contains('rfo')&&!window.__o){window.__o=performance.now();window.__v=[document.querySelectorAll('.trip').length,!!document.getElementById('stOpen'),document.querySelectorAll('.dlg.show').length]}}).observe(document,{subtree:true,childList:true,attributes:true})"""
def rl(r):
    if 'firebase-app-compat' in r.request.url:return r.fulfill(status=200,content_type='text/javascript',body=LANG)
    return rt(r)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':390,'height':844}).new_page();h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(300);ok('Host ohne Anmeldung: Ladebildschirm zuerst',h.is_visible('#rfx') and h.inner_text('#rfx .rfa')=='Tripplanner' and not h.is_visible('#rfx .rfu'))
    h.wait_for_timeout(2200);ok('danach die Anmeldung',not h.is_visible('#rfx') and h.is_visible('#loginDlg'))
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(900);h.context.close()
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};LK='index.html?trip=lofoten&k=GEHEIMGEHEIM12'
    for w,cs,rm in((390,'dark','no-preference'),(1200,'light','no-preference'),(320,'light','reduce')):
        x=b.new_context(viewport={'width':w,'height':844},is_mobile=w<800,has_touch=w<800,color_scheme=cs,reduced_motion=rm);err=lambda e:bad.append(str(e)[:250])
        c=x.new_page();c.on('pageerror',err);c.route('**/*',rt);c.goto(B+LK);c.wait_for_timeout(2500);c.evaluate("X(\"setMe('Pauline')\")");c.close()
        def start(url,name):
            c=x.new_page();c.on('pageerror',err);c.route('**/*',rl);c.add_init_script(LOG);c.goto(B+url,wait_until='commit')
            c.wait_for_function("window.__r",timeout=5000)
            c.wait_for_timeout(700);c.screenshot(path=O+f't69_{w}.png')
            c.wait_for_function("window.__o",timeout=14000);r=c.evaluate("[window.__r,window.__o,window.__v,Math.max(...Object.values(window.__k||{x:0}))]");c.wait_for_timeout(1800);sh=c.evaluate("window.__cls.filter(e=>e[0]>window.__o).reduce((a,e)=>a+e[1],0)")
            ok(f'{w} {name}: sofort da, weg erst wenn alles geladen ist',r[0][0]=='grid' and 'rfs' in r[0][1] and r[1]>r[3] and r[1]>=1250,(r,))
            ok(f'{w} {name}: danach springt nichts mehr',sh<.002 and not c.is_visible('#rfx') and not c.evaluate("document.documentElement.className"),sh);return c,r
        c,r=start('index.html?app=1','App-Start');ok(f'{w} Übersicht mit Trip und Statistik schon fertig',r[2][0]==1 and r[2][1] and c.evaluate("X('view')")=='trips',r[2]);c.screenshot(path=O+f't69_{w}b.png')
        # im Hintergrund und zurück: keine Ladeansicht
        c.evaluate("document.dispatchEvent(new Event('visibilitychange'));dispatchEvent(new Event('pageshow'));dispatchEvent(new Event('focus'))");c.wait_for_timeout(300);ok(f'{w} zurück aus dem Hintergrund: kein Ladebildschirm',not c.is_visible('#rfx'));c.close()
        c,r=start(LK,'Einladungs-Link');ok(f'{w} Trip offen',c.evaluate("X('view')")=='trip');c.close();x.close()
    # eine Sammlung kommt nie: trotzdem nach gut 5 Sekunden frei; Firebase nicht erreichbar: spätestens nach 12
    x=b.new_context(viewport={'width':390,'height':844});c=x.new_page();c.route('**/*',rl);c.add_init_script("window.__tot='/polls'");c.goto(B+LK);c.wait_for_timeout(3500);an=c.is_visible('#rfx');c.wait_for_timeout(4500);ok('eine Sammlung fehlt: Seite wird trotzdem frei',an and not c.is_visible('#rfx'),an);c.close()
    c=x.new_page();c.route('**/*',lambda r:None if 'firebasejs' in r.request.url else rt(r));c.goto(B+LK,wait_until='commit');c.wait_for_timeout(6500);sp=c.evaluate("getComputedStyle(document.querySelector('#rfx small')).opacity");c.screenshot(path=O+'t69_lang.png');c.wait_for_timeout(6800);ok('ohne Verbindung: Hinweis nach 5 Sekunden, nach 12 frei',float(sp)>.8 and not c.is_visible('#rfx'),sp)
    b.close()
print(bad);srv.shutdown()
