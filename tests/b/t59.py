import os,sys
sys.path.insert(0,'.')
# Neuladen bleibt auf der Übersicht oder im Trip; Kasse: Bearbeiten nur über den eigenen Knopf und nur, wer darf
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8860);B='http://127.0.0.1:8860/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    ok('im Trip',V(h)=='trip');h.reload();anmelden(h);ok('Neuladen im Trip bleibt im Trip',V(h)=='trip')
    X('showTrips()');h.wait_for_timeout(400)
    with h.expect_navigation(timeout=15000):h.click('#rfBtn')
    anmelden(h);ok('Host: Aktualisieren bleibt auf der Übersicht',V(h)=='trips' and h.is_visible('#tripList') and h.locator('.trip').count()>0,V(h))
    h.reload();anmelden(h);ok('auch beim Neuladen über den Browser',V(h)=='trips')
    h.locator('.trip').first.click();h.wait_for_timeout(600);h.reload();anmelden(h);ok('Trip geöffnet: Neuladen bleibt dort',V(h)=='trip')
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};L='index.html?trip=lofoten&k=GEHEIMGEHEIM12'
    c=seite(360,'dark',L);c.evaluate("X(\"setMe('Pauline')\")");weg(c);c.wait_for_timeout(400);ok('Einladungs-Link öffnet den Trip',V(c)=='trip')
    c.evaluate("X('showTrips()')");c.wait_for_timeout(300)
    with c.expect_navigation(timeout=15000):c.click('#rfBtn')
    c.wait_for_timeout(1800);ok('Crew: Aktualisieren bleibt auf der Übersicht, auch mit Link in der Adresse',V(c)=='trips',V(c))
    c.goto(B+'index.html');c.wait_for_timeout(300);c.goto(B+L);c.wait_for_timeout(1800);ok('Link erneut antippen öffnet den Trip',V(c)=='trip')
    # Kasse
    X("showTrips()");h.locator('.trip').first.click();h.wait_for_timeout(500)
    X("P.comments.push(cleanExp({id:'h1',k:'exp',who:me,ti:'Hostel',cat:'schlaf',amt:80,cur:'EUR',payer:me,fw:people(),day:'2026-12-22',at:1,byUid:UID(),pl:{n:'Oslo Hostel am Hauptbahnhof',lat:59.91,lng:10.75}}));save()");h.wait_for_timeout(500);weg(c)
    c.click('[data-tab=kasse]');c.wait_for_timeout(400);c.evaluate("X(\"P.comments.push(cleanExp({id:'c1',k:'exp',who:me,ti:'Einkauf',cat:'einkauf',amt:20,cur:'EUR',payer:me,fw:people(),day:'2026-12-23',at:2,byUid:UID()}));P.comments.push(cleanExp({id:'c2',k:'pay',who:me,amt:5,cur:'EUR',payer:me,fw:[P.host],day:'2026-12-23',at:3,byUid:UID()}));save()\")");c.wait_for_timeout(700)
    K=lambda p,t:p.locator('#vKasse .kxr',has_text=t)
    ok('Crew: Bearbeiten nur am eigenen Eintrag',K(c,'Einkauf').locator('.kxe').count()==1 and K(c,'Hostel').locator('.kxe').count()==0 and c.locator('#vKasse .kxe').count()==2)
    ok('Zahlung zeigt Löschen',K(c,'Ausgleich').locator('.kxe').inner_text().strip()=='Löschen')
    K(c,'Einkauf').locator('.kex').click();c.wait_for_timeout(300);ok('Antippen der Ausgabe öffnet nichts',c.locator('.dlg.show').count()==0)
    c.screenshot(path=O+'bearb_crew_360.png',full_page=True)
    h.click('[data-tab=kasse]');h.wait_for_timeout(500);ok('Host: Bearbeiten an allen Einträgen',h.locator('#vKasse .kxe').count()==3);h.screenshot(path=O+'bearb_host_390.png',full_page=True)
    K(h,'Einkauf').locator('.kxe').click();h.wait_for_timeout(300);ok('Fenster zum Bearbeiten',h.inner_text('#kaT')=='Ausgabe ändern');h.fill('#kaAmt','24');h.click('#kaForm .ok');h.wait_for_timeout(700)
    d=S.DB.get('trips/lofoten/comments/c1');ok('Host ändert fremden Eintrag, er gehört weiter der Crew',d and d['amt']==24 and d['who']=='Pauline' and d['byUid'].startswith('anon'),d)
    c.wait_for_timeout(700);ok('Crew kann ihn danach weiter bearbeiten',K(c,'Einkauf').locator('.kxe').count()==1 and '24,00' in K(c,'Einkauf').inner_text());K(c,'Einkauf').locator('.kxe').click();c.wait_for_timeout(300);c.fill('#kaTi','Einkauf Rema');c.click('#kaForm .ok');c.wait_for_timeout(700);ok('eigene Änderung gespeichert',sum(v.get('ti')=='Einkauf Rema' for v in S.DB.values())==1 and not any(v.get('ti')=='Einkauf' for v in S.DB.values()))
    K(h,'Hostel').locator('.kxp').click();h.wait_for_timeout(1900);ok('Karte: Bearbeiten am Ort',h.locator('.xpop .kxe').count()==1);h.locator('#map').screenshot(path=O+'bearb_karte_390.png');h.locator('.xpop .kxe').click();h.wait_for_timeout(400);ok('öffnet das Fenster',h.is_visible('#kaDlg'));weg(h)
    X("(()=>{const s=route()[1],e=P.comments.find(x=>x.id==='h1');e.pl={n:s.name,lat:s.lat,lng:s.lng,id:s.id};save();map.closePopup();openSheet(s.id)})()") if X('typeof openSheet')=='function' else X("(()=>{const s=route()[1],e=P.comments.find(x=>x.id==='h1');e.pl={n:s.name,lat:s.lat,lng:s.lng,id:s.id};save();map.closePopup();plGo(e)})()")
    h.wait_for_timeout(1500);ok('Punkt auf der Karte: Bearbeiten im Feld',h.locator('#sheet .kxe').count()==1);
    if h.locator('#sheet .kxe').count():h.locator('#sheet .kxe').scroll_into_view_if_needed();h.wait_for_timeout(200);h.screenshot(path=O+'bearb_punkt_390.png');h.locator('#sheet .kxe').click();h.wait_for_timeout(400);ok('öffnet auch dort',h.is_visible('#kaDlg'))
    for p in(h,c):ok('nichts läuft aus dem Bild',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    b.close()
print(bad);srv.shutdown()
