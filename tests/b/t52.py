import os,sys,datetime as D
sys.path.insert(0,'.')
from fragen import ja
# Termin finden, Trip als Vorlage, Trip ohne Termin
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8852);B='http://127.0.0.1:8852/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    b=pw.chromium.launch();Z=D.datetime.fromisoformat('2027-01-10T10:00:00+01:00')
    h=b.new_context(viewport={'width':1366,'height':900},color_scheme='light').new_page();h.clock.install(time=Z);h.on('pageerror',lambda e:bad.append('host '+str(e)[:200]));h.on('dialog',lambda d:d.accept());h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X=lambda c,p=h:p.evaluate('c=>X(c)',c)
    X("P.crew=['Robin','Pauline'];P.start='2027-07-01';P.end='2027-07-10';const R=route();R[0].arr=R[0].dep='2027-07-01';R[7].arr='2027-07-05';R[7].dep='2027-07-07';R[0].lbs='ok';R[0].lbn='X1';R[0].num='ICE 1';P.meals=[cleanMeal({id:'m20270703d',day:'2027-07-03',slot:'d',dish:'Suppe'})];P.pack=[['Zelt',['Robin']],['Seife',[]],['Buch',['~']]].map((a,i)=>({id:'k'+i,text:a[0],cat:'',whos:a[1],qty:1,cnt:{},links:[],note:'',prio:i===0,by:'Robin',byUid:'',u:1}));P=T.trips[0]=cleanTrip(P);save()");h.wait_for_timeout(500)
    h.click('[data-tab=crew]');h.wait_for_timeout(200);h.click('[data-fdnew]');h.wait_for_timeout(200);h.fill('#fdF','2027-06-20');h.fill('#fdZ','2027-08-05');h.fill('#fdL','70');h.click('#fdForm .ok');ok('zu lange Reise abgelehnt','passt nicht' in h.inner_text('#fdErr'));h.fill('#fdL','5');h.click('#fdForm .ok');h.wait_for_timeout(500);ok('Suche läuft',S.DB['trips/lofoten'].get('find')=={'on':True,'from':'2027-06-20','to':'2027-08-05','len':5},S.DB['trips/lofoten'].get('find'))
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    def crew(n,w,cs):
        f=b.new_context(viewport={'width':w,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme=cs).new_page();f.clock.install(time=Z);f.on('pageerror',lambda e:bad.append('crew '+str(e)[:200]));f.on('dialog',lambda d:d.accept());f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1600);f.evaluate("n=>X('setMe('+JSON.stringify(n)+')')",n);f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(500);return f
    f=crew('Robin',390,'light');f.click('#todoBar');f.wait_for_timeout(200);ok('steht bei den To-dos',f.locator('[data-tdgo=free]').count()==1);f.click('[data-tdgo=free]');f.wait_for_timeout(400)
    for d in range(12,24):f.click(f'[data-fd="2027-07-{d:02d}"]')
    f.click('[data-fb=m]')
    for d in (24,25):f.click(f'[data-fd="2027-07-{d}"]')
    f.wait_for_timeout(1400);v=S.DB.get('trips/lofoten/people/free_Robin',{});ok('gespeichert in der Datenbank',len(v.get('free',{}).get('y',[]))==12 and v['free']['m']==['2027-07-24','2027-07-25'],v);ok('nichts läuft aus dem Bild',f.evaluate('document.documentElement.scrollWidth<=innerWidth'));f.locator('#freeBox').screenshot(path=O+'termin_390_hell.png')
    g=crew('Pauline',320,'dark');g.click('[data-tab=crew]');g.wait_for_timeout(300);g.click('[data-fmon="2027-07"]');
    for d in (12,13,14,15,20):g.click(f'[data-fd="2027-07-{d}"]')
    g.wait_for_timeout(1400);g.click('[data-fm="1"]');g.wait_for_timeout(300);t=g.locator('.fwin').first.inner_text().replace('\n',' ');ok('320 px ohne Überlauf',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    X("P.free['Schmül']={y:['2027-07-21','2027-07-22','2027-07-23','2027-07-24','2027-07-25','2027-07-26'],m:[]};save()");h.wait_for_timeout(600);h.click('[data-fm="1"]');h.wait_for_timeout(300);t=h.locator('.fwin').first.inner_text().replace('\n',' ');ok('bester Zeitraum','21.07' in t and '25.07' in t and '2 von 3 können, 1 vielleicht' in t,t);h.locator('#freeBox').screenshot(path=O+'termin_pc.png');g.wait_for_timeout(300);g.locator('#freeBox').screenshot(path=O+'termin_320_dunkel.png')
    ok('keine Übernahme durch die Crew',g.locator('[data-ftake]').count()==0)
    h.locator('[data-ftake]').first.click();ja(h);h.wait_for_timeout(600);r=X("[P.start,P.end,P.find.on,route()[0].arr,route()[7].arr,route()[7].dep,P.meals[0].id,P.meals[0].day]");ok('Zeitraum übernommen, Halte und Essen verschoben',r==['2027-07-21','2027-07-25',False,'2027-07-21','2027-07-25','2027-07-27','m20270723d','2027-07-23'],r);ok('alte Mahlzeit nicht mehr in der Datenbank','trips/lofoten/meals/m20270703d' not in S.DB)
    X("P.end='2027-07-30';save()")
    # Vorlage
    h.click('#setBtn');h.wait_for_timeout(200);h.click('#tUse');h.wait_for_timeout(300);ok('Vorlage vorgewählt',h.input_value('#tTpl')=='lofoten' and h.is_visible('#tTplO'),h.inner_text('#tTplO').replace('\n',' '));h.fill('#tName','Schweden 2028');h.fill('#tStart','2028-06-01');h.fill('#tEnd','2028-06-10');h.check('#tpC');h.screenshot(path=O+'vorlage_dlg.png');h.click('#tOk');h.wait_for_timeout(900)
    r=X("({t:P.title,s:route().map(s=>[s.name,s.arr,s.dep,s.mode]),n:route()[0].num+(route()[0].lbs||''),k:P.pack.map(k=>[k.text,k.whos]),c:P.crew,m:P.comments.length,ids:P.stops.some(s=>T.trips[0].stops.some(x=>x.id===s.id))})");ok('Vorlage: Route mit neuen Tagen',r['t']=='Schweden 2028' and len(r['s'])==8 and r['s'][0][1]=='2028-06-01' and r['s'][7][1:3]==['2028-06-05','2028-06-07'] and r['n']=='' and not r['ids'],r['s'][7]);ok('Vorlage: Packliste und Crew',r['k']==[['Zelt',['?']],['Seife',[]],['Buch',['~']]] and r['c']==['Robin','Pauline'],r['k']);ok('Original unverändert',X("T.trips.find(t=>t.id==='lofoten').stops.length")==8)
    h.click('#allTrips');h.wait_for_timeout(400);ok('Countdown in der Übersicht','192 Tage' in h.inner_text('#hubHero').replace('\n',' '),h.locator('.cdn').all_inner_texts());h.locator('#vTrips').screenshot(path=O+'uebersicht.png')
    h.click('#newTrip');h.wait_for_timeout(200);h.fill('#tName','Offen');h.click('#tOk');ok('ohne Termin nur mit Schalter','Bitte Name' in h.inner_text('#tErr'));h.check('#tOpenC');h.click('#tOk');h.wait_for_timeout(700);ok('Trip ohne Termin öffnet die Suche',h.is_visible('#fdDlg') and X('P.title')=='Offen');h.click('#fdForm .ok');h.wait_for_timeout(400);ok('Suche für neuen Trip',X('P.find.on') and h.is_visible('#freeBox .fcal'))
    b.close()
print(bad);srv.shutdown()
