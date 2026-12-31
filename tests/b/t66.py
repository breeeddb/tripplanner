import os,sys
sys.path.insert(0,'.')
# App-Start: frisch auf der Übersicht, Neuladen und Hintergrund bleiben im Trip; Trip löschen mit Warnung und Halten
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8867);B='http://127.0.0.1:8867/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    def seite(w,cs,url):
        p=b.new_context(viewport={'width':w,'height':844},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs).new_page();p.on('pageerror',lambda e:bad.append(str(e)[:250]));p.route('**/*',rt);p.goto(B+url);p.wait_for_timeout(1300);return p
    weg=lambda p:p.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))")
    h=seite(390,'light','host.html');h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X=lambda c:h.evaluate('c=>X(c)',c);V=lambda p:p.evaluate("X('view')")
    def anmelden(p):
        p.wait_for_timeout(1500)
        if p.is_visible('#liMail'):p.fill('#liMail','schmuel@example.com');p.fill('#liPw','geheim');p.click('#liOk');p.wait_for_timeout(1500)
    # Neues Fenster im selben Browser = App war ganz zu: gespeicherte Daten da, Fenster-Gedächtnis leer
    def neu(alt,url):
        c=alt.context;alt.close();p=c.new_page();p.on('pageerror',lambda e:bad.append(str(e)[:250]));p.route('**/*',rt);p.goto(B+url);anmelden(p) if 'host' in url else p.wait_for_timeout(1800);return p
    ok('im Trip',V(h)=='trip' and h.evaluate("!!localStorage.getItem('nordwaerts-cur')"))
    h.evaluate("document.dispatchEvent(new Event('visibilitychange'))");h.wait_for_timeout(300);ok('im Hintergrund offen: bleibt im Trip',V(h)=='trip')
    h.reload();anmelden(h);ok('Neuladen bleibt im Trip',V(h)=='trip')
    h=neu(h,'host.html?app=1');ok('Host-App neu gestartet: Übersicht',V(h)=='trips' and h.locator('.trip').count()>0,V(h))
    h.locator('.trip').first.click();h.wait_for_timeout(600);h.reload();anmelden(h);ok('App: Neuladen im Trip bleibt im Trip',V(h)=='trip')
    h.goto('about:blank');h.goto(B+'host.html?app=1');anmelden(h);ok('neuer App-Start trotz altem Fenster-Gedächtnis: Übersicht',V(h)=='trips',V(h))
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};L='index.html?trip=lofoten&k=GEHEIMGEHEIM12'
    c=seite(360,'dark',L);c.evaluate("X(\"setMe('Pauline')\")");weg(c);ok('Einladungs-Link öffnet den Trip',V(c)=='trip')
    c=neu(c,'index.html?app=1');ok('Crew-App neu gestartet: Übersicht mit Trip',V(c)=='trips' and c.locator('.trip').count()==1,V(c))
    c=neu(c,L);ok('Link in neuem Fenster öffnet den Trip',V(c)=='trip')
    # Trip löschen
    h.locator('.trip').first.click();h.wait_for_timeout(600);weg(h);n0=X('T.trips.length');h.click('#setBtn');h.wait_for_timeout(500)
    ok('Crew sieht kein Löschen',c.evaluate("X(\"$('tDel').hidden||$('setBtn').hidden||!$('setBtn').offsetParent\")"))
    h.locator('#tDel').scroll_into_view_if_needed();h.click('#tDel');h.wait_for_timeout(500)
    tx=h.inner_text('#cfP');ok('Warnung nennt Trip und Umfang',h.is_visible('#cfDlg') and 'Lofoten' in tx and 'Halte' in tx and 'nicht rückgängig' in tx,tx)
    ok('Fenster liegt vorn',h.evaluate("(()=>{const r=document.getElementById('cfOk').getBoundingClientRect();return document.elementFromPoint(r.left+r.width/2,r.top+r.height/2).closest('#cfOk')!==null})()"))
    h.screenshot(path=O+'t66.png')
    h.click('#cfOk');h.wait_for_timeout(500);ok('kurzes Tippen löscht nicht',X('T.trips.length')==n0 and h.is_visible('#cfDlg'))
    h.click('#cfDlg .no');h.wait_for_timeout(500);ok('Abbrechen löscht nicht',X('T.trips.length')==n0 and 'trips/lofoten' in S.DB)
    h.click('#tDel');h.wait_for_timeout(500);r=h.locator('#cfOk').bounding_box();h.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);h.mouse.down();h.wait_for_timeout(1350);h.mouse.up();h.wait_for_timeout(400)
    h.screenshot(path=O+'t66b.png');h.wait_for_timeout(1700)
    ok('Halten löscht und führt zur Übersicht',X('T.trips.length')==n0-1 and V(h)=='trips' and not h.is_visible('#cfDlg') and not h.is_visible('#tripDlg'))
    h.wait_for_timeout(600);rest=[k for k in S.DB if k.startswith('trips/lofoten')];ok('in der Datenbank ist nichts übrig',not rest,rest[:5])
    b.close()
print(bad);srv.shutdown()
