import os,sys
sys.path.insert(0,'.')
# Erinnerungen zur Kasse: Ausgaben eintragen, Beträge ausgleichen
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8862);B='http://127.0.0.1:8862/';bad=[];O=os.environ.get('OUT','out')+'/'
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
        p=b.new_context(viewport={'width':w,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme=cs).new_page();p.on('pageerror',lambda e:bad.append(str(e)[:250]));p.route('**/*',rt);p.goto(B+url);p.wait_for_timeout(1300);return p
    weg=lambda p:p.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))")
    X=lambda p,c:p.evaluate('c=>X(c)',c);PG=lambda:[v for v in S.DB.values() if v.get('t')=='#ping'];AK=lambda:[(v['who'],v['ref']) for v in S.DB.values() if v.get('t')=='#ack']
    h=seite(390,'light','host.html');h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(600)
    X(h,"P.crew=['Pauline','Tom'];save()");S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};h.click('[data-tab=kasse]');h.wait_for_timeout(300)
    ok('leere Kasse: nur ans Eintragen erinnern',h.locator('[data-krem=exp]').count()==1 and h.locator('[data-krem=pay]').count()==0)
    h.click('[data-krem=exp]');h.wait_for_timeout(300);an=lambda:h.evaluate("[...document.querySelectorAll('#rmKinds input:checked')].map(i=>i.value)")
    ok('Eintragen ist vorausgewählt, Ausgleichen gesperrt',an()==['exp'] and h.is_disabled('#rmKinds [value=pay]'),an());h.click('#remForm .ok');h.wait_for_timeout(500);ok('gesendet an alle',len(PG())==1 and PG()[0]['kinds']==['exp'] and PG()[0]['to']==[],PG())
    c=seite(360,'dark','index.html?trip=lofoten&k=GEHEIMGEHEIM12');X(c,"setMe('Pauline')");weg(c);c.wait_for_timeout(500);t=seite(390,'light','index.html?trip=lofoten&k=GEHEIMGEHEIM12');X(t,"setMe('Tom')");weg(t);t.wait_for_timeout(500)
    ok('Crew sieht sie in der To-do-Leiste','Erinnerung von' in c.inner_text('#todoBar'));c.click('#todoBar');c.wait_for_timeout(300);x=c.inner_text('#tdList .ping');ok('Text stimmt','Ausgaben eintragen' in x and 'Du gibst' not in x,x)
    c.click('#tdList .ping [data-tdgo]');c.wait_for_timeout(400);ok('Knopf führt in die Kasse',X(c,'tab')=='kasse');ok('Crew hat keine Erinnern-Knöpfe',c.locator('[data-krem]').count()==0)
    c.click('#todoBar');c.wait_for_timeout(200);c.locator('#tdList .ping [data-tdack]').click();c.wait_for_timeout(500);ok('Erledigt kommt an',[a[0] for a in AK()]==['Pauline'],AK());weg(c)
    # Ausgleichen: Pauline schuldet, Tom ist ausgeglichen
    X(h,"P.comments.push(cleanExp({id:'e1',k:'exp',who:me,ti:'Hostel',cat:'schlaf',amt:50,cur:'EUR',payer:me,fw:[me,'Pauline'],day:'2026-12-22',at:1,byUid:UID()}));save()");h.wait_for_timeout(600)
    h.screenshot(path=O+'erin_kasse_390.png',full_page=True);h.click('[data-krem=pay]');h.wait_for_timeout(300);ok('nur wer schuldet ist ausgewählt',X(h,'rmSel')==['Pauline'] and an()==['pay'],(X(h,'rmSel'),an()));h.screenshot(path=O+'erin_dlg_390.png')
    h.click('#rmWho [data-rw=""]');h.click('#remForm .ok');h.wait_for_timeout(700)
    ok('Tom schuldet nichts und bekommt nichts angezeigt',X(t,"todos().filter(x=>x.ping&&x.k.includes('pay')).length")==0);c.click('#todoBar');c.wait_for_timeout(300);x=c.inner_text('#tdList .ping');ok('Pauline sieht ihren Betrag','Beträge ausgleichen' in x and 'Du gibst' in x and '25,00' in x,x);ok('Knöpfe nebeneinander unter dem Text',c.evaluate("(()=>{const p=document.querySelector('#tdList .ping'),b=[...p.querySelectorAll('.row button')].map(e=>e.getBoundingClientRect());return b.every(r=>r.height<60&&r.left>=p.querySelector('b').getBoundingClientRect().left-1)})()"));c.wait_for_timeout(3500);c.screenshot(path=O+'erin_crew_360.png');weg(c)
    h.click('[data-tab=crew]');h.wait_for_timeout(300);x=h.locator('#pingList .ping').first.inner_text();ok('Host sieht den Stand','✓ Tom' in x and '○ Pauline' in x,x);h.locator('#pingList').screenshot(path=O+'erin_liste_390.png')
    c.click('[data-tab=kasse]');c.wait_for_timeout(300);c.click('[data-kpaid]');c.wait_for_timeout(300);c.click('#cfOk',delay=1400);c.wait_for_timeout(1900)
    ok('nach „Bezahlt“ ist die Erinnerung erledigt',X(c,"todos().filter(x=>x.ping).length")==0 and sum(a[0]=='Pauline' for a in AK())==2,AK())
    X(h,"P.comments.push(cleanExp({id:'e2',k:'exp',who:me,ti:'Bus',cat:'fahrt',amt:10,cur:'EUR',payer:me,fw:[me,'Pauline'],day:'2026-12-23',at:2,byUid:UID()}));save()");c.wait_for_timeout(600);ok('neue Schulden holen die alte Erinnerung nicht zurück',X(c,"todos().filter(x=>x.ping).length")==0)
    X(h,"openRem()");h.wait_for_timeout(200);ok('aus dem Crew-Reiter wie bisher mit Packliste',an()==['pack'] and h.locator('#rmKinds [value=exp]').count()==1);h.check('#rmKinds [value=pay]');h.evaluate("window.open=u=>{window.__wa=u}");h.click('#rmWa');h.wait_for_timeout(300);w=h.evaluate("decodeURIComponent(window.__wa)");ok('WhatsApp nennt die Beträge','Beträge ausgleichen' in w and 'Pauline → ' in w and '5,00' in w,w)
    X(h,"P.kasseOn=false;save()");h.wait_for_timeout(500);X(h,"openRem()");ok('Kasse aus: keine Kassen-Punkte',h.locator('#rmKinds [value=exp],#rmKinds [value=pay]').count()==0);c.wait_for_timeout(300);ok('Crew sieht dann nur den Rest',X(c,"todos().filter(x=>x.ping).map(x=>x.k)")==[['pack']])
    for p in(h,c):ok('nichts läuft aus dem Bild',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    b.close()
print(bad);srv.shutdown()
