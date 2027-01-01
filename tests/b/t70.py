import os,sys
sys.path.insert(0,'.')
# Hauptseite: nächste Reise groß, ihre Route auf der Karte, runde Knöpfe, kein leerer Streifen über der Karte
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8871);B='http://127.0.0.1:8871/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    import datetime as D
    X("showTrips()");h.wait_for_timeout(400);ok('ohne Datum: keine nächste Reise, Hinweis, Trip in der Liste',h.is_visible('.hno') and h.locator('.trip').count()==1 and h.inner_text('#title')=='Deine Reisen' and not h.is_visible('#hubAll'))
    d=lambda n:(D.date.today()+D.timedelta(n)).isoformat()
    Z="""(()=>{const g=(id,ti,a,b,S)=>cleanTrip({id,title:ti,start:a,end:b,host:'Schmül',crew:['Tom'],stops:S.map((x,i)=>({id:id+i,name:x[0],lat:x[1],lng:x[2],mode:x[3]||'train',role:'stop',order:i+1,u:1}))});
    T.trips=[g('n1','Nordkap','%s','%s',[['Würzburg',49.8,9.93],['Stockholm',59.33,18.06],['Nordkap',71.17,25.78]]),g('n2','Südafrika mit einem ziemlich langen Namen','%s','%s',[['Frankfurt',50.03,8.57,'flight'],['Kapstadt',-33.92,18.42]]),g('n3','Alt','%s','%s',[['Rom',41.9,12.5]])];hubSig='';render()})()"""
    set_=lambda a,b,c,e:(X(Z%(d(a),d(b),d(c),d(e),d(-90),d(-80))),h.wait_for_timeout(600))
    Q="""()=>{const b=s=>{const e=document.querySelector(s);if(!e||!e.offsetWidth)return null;const r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]},vis=['#sMag','#rfBtn','#meBtn','#fsBtn','#lyrBtn','#hubAll','.leaflet-control-zoom','.leaflet-control-attribution'].map(s=>[s,b(s)]).filter(x=>x[1]);
      const hit=[];const hero=innerWidth<700?[['#mast',b('#mast')]]:[];const L=[...vis,...hero];for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const p=L[i][1],q=L[j][1];if(p[0]<q[2]-1&&q[0]<p[2]-1&&p[1]<q[3]-1&&q[1]<p[3]-1)hit.push(L[i][0]+' '+L[j][0])}
      const ov=vis.filter(x=>x[0]!=='.leaflet-control-attribution').concat(hero),pins=[...document.querySelectorAll('.tpin')].map(e=>{const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}),zu=pins.filter(p=>ov.some(o=>p[0]>o[1][0]&&p[0]<o[1][2]&&p[1]>o[1][1]&&p[1]<o[1][3])).length,m=b('#map');
      const frei=['#sMag','#rfBtn','#meBtn','#fsBtn','#lyrBtn','#hubAll'].filter(s=>{const r=b(s);if(!r)return true;const e=document.elementFromPoint((r[0]+r[2])/2,(r[1]+r[3])/2);return!e||!e.closest(s)});
      return{hit,pins:pins.length,zu,raus:pins.filter(p=>p[0]<m[0]||p[0]>m[2]||p[1]<m[1]||p[1]>m[3]).length,frei,breit:document.documentElement.scrollWidth-innerWidth}}"""
    oben=lambda:X("map.latLngToContainerPoint([85.05,0],map.getZoom()).y")
    for w,H,cs in((390,844,'light'),(320,568,'dark'),(430,932,'dark'),(844,390,'light'),(768,1024,'light'),(1280,800,'light')):
        h.set_viewport_size({'width':w,'height':H});h.emulate_media(color_scheme=cs);X("hubAll=false;if(SMALL())lyrSet(false);0");h.wait_for_timeout(200);set_(40,54,200,214)
        r=h.evaluate(Q);ok(f'{w}x{H} nächste Reise: nur ihre Route, alles frei und erreichbar',r['pins']==3 and not r['hit'] and not r['zu'] and not r['raus'] and not r['frei'] and r['breit']<=0 and oben()<=1,(r,oben()))
        h.click('#hubAll');h.wait_for_timeout(700);r=h.evaluate(Q);ok(f'{w}x{H} alle Reisen: kein leerer Streifen',r['pins']==6 and not r['raus'] and oben()<=1,(r,oben()))
        X("map.setZoom(0,{animate:false});map.panBy([0,-900],{animate:false})");h.wait_for_timeout(500);ok(f'{w}x{H} ganz herausgezoomt und hochgeschoben: kein Streifen',oben()<=1,oben())
        h.click('#hubAll');h.wait_for_timeout(300)
    h.set_viewport_size({'width':390,'height':844});h.wait_for_timeout(300);set_(40,54,200,214)
    t=h.inner_text('#hubHero').replace('\n',' ');ok('Karte der nächsten Reise',all(x in t for x in('Nächste Reise','Nordkap','40 Tage','3 Halte','2 Personen','Öffnen')),t)
    ok('Liste: nur die weiteren, Vergangenes zuletzt',h.locator('.trip h3').all_inner_texts()==['Südafrika mit einem ziemlich langen Namen','Alt'] and h.inner_text('#tlH')=='Weitere Reisen')
    for w,H in((390,844),(1280,800)):
        h.set_viewport_size({'width':w,'height':H});h.wait_for_timeout(400)
        ok(f'{w} auf der Karte liegen nur Kartenknöpfe',h.evaluate("(()=>{const m=document.querySelector('.mapbox').getBoundingClientRect();return['#rfBtn','#meBtn'].every(q=>{const e=document.querySelector(q),r=e.getBoundingClientRect();return r.width>=42&&!e.closest('.mapbox')&&(r.bottom<=m.top||r.right<=m.left)})})()"))
    h.set_viewport_size({'width':390,'height':844});h.evaluate("scrollTo(0,500)");h.wait_for_timeout(300);ok('Kopfzeile bleibt beim Scrollen oben',abs(h.locator('.hubtop').bounding_box()['y'])<1)
    h.evaluate("scrollTo(0,0)");h.click('#meBtn');h.wait_for_timeout(350);ok('Profilmenü mit Abmelden',h.is_visible('#meOut') and 'Schmül' in h.inner_text('#meMenu') and 'Host' in h.inner_text('#meMenu'));h.keyboard.press('Escape');ok('Esc schließt es',not h.is_visible('#meMenu'))
    h.click('#meBtn');h.mouse.click(195,300);h.wait_for_timeout(200);ok('Tippen daneben schließt es',not h.is_visible('#meMenu'))
    h.click('#hubAll');h.wait_for_timeout(800);bb=max([e.bounding_box() for e in h.locator('.tpin').all()],key=lambda b:b['y']);h.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']/2);h.wait_for_timeout(900)
    ok('Punkt antippen zeigt Name und Knopf',h.is_visible('.tpop') and 'Südafrika' in h.inner_text('.tpop') and h.locator('.tpop').bounding_box()['width']>=200);h.click('.tpop button');h.wait_for_timeout(500);ok('öffnet die Reise',X('view')=='trip' and X('P.id')=='n2' and not h.is_visible('#hubTr') and not h.is_visible('#hubAll') and not h.is_visible('#hubHero') and h.is_visible('#title'))
    X("showTrips()");set_(40,54,200,214);h.click('.hh');h.wait_for_timeout(500);ok('Öffnen-Knopf öffnet die nächste Reise',X('view')=='trip' and X('P.id')=='n1');X("showTrips()")
    set_(0,13,200,214);t=h.inner_text('#hubHero').replace('\n',' ');ok('am ersten Tag: unterwegs, Tag 1 von 14','Ihr seid unterwegs' in t and 'Tag 1' in t and 'von 14' in t,t)
    set_(-13,0,200,214);t=h.inner_text('#hubHero').replace('\n',' ');ok('am letzten Tag: Tag 14 von 14','Tag 14' in t and 'von 14' in t,t)
    set_(-20,-6,1,5);t=h.inner_text('#hubHero').replace('\n',' ');ok('danach die nächste, 1 Tag','Südafrika' in t and '1 Tag' in t and 'Morgen' in t,t)
    set_(-60,-50,-40,-30);ok('alles vorbei: normale Liste, alle Reisen auf der Karte',h.locator('.trip').count()==3 and not h.locator('.hh').count() and h.locator('.tpin').count()==6 and h.is_visible('#title'))
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};c=seite(360,'dark','index.html?trip=lofoten&k=GEHEIMGEHEIM12');c.evaluate("X(\"setMe('Pauline');showTrips()\")");c.wait_for_timeout(400);weg(c);c.click('#meBtn');c.wait_for_timeout(350);ok('Crew: Profil ohne Abmelden',not c.locator('#meOut').count() and 'Crew' in c.inner_text('#meMenu') and 'Pauline' in c.inner_text('#meMenu'),c.inner_text('#meMenu'))
    b.close()
print(bad);srv.shutdown()
