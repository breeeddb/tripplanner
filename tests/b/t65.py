import os,sys
sys.path.insert(0,'.')
# Reisestatistik: großer Knopf, Fenster, Verkehrsmittel, CO2, Rekorde, Jahreswahl
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8866);B='http://127.0.0.1:8866/';bad=[];O=os.environ.get('OUT','out')+'/'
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
LUM="q=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),L=v=>{c.clearRect(0,0,1,1);c.fillStyle=v;c.fillRect(0,0,1,1);return[...c.getImageData(0,0,1,1).data].slice(0,3).map(x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0)},e=document.querySelector(q[0]),a=L(getComputedStyle(e).color),b=L(getComputedStyle(document.querySelector(q[1])).backgroundColor);return(Math.max(a,b)+.05)/(Math.min(a,b)+.05)}"
DATA="""(()=>{const g=(id,ti,a,b,S,cr)=>cleanTrip({id,title:ti,start:a,end:b,host:'Schmül',crew:cr,av:{Pauline:'fox|#e65100',Tom:'bear|#2a64c9'},stops:S.map((x,i)=>({id:id+i,name:x[0],lat:x[1],lng:x[2],mode:x[3],nights:x[4]||0,role:x[5]||'stop',cc:x[6],order:i+1,u:1}))});
T.trips=[g('lofoten','Nordwärts zu den Lofoten','2027-08-10','2027-08-30',[['Würzburg',49.8,9.93,'train',0,'start','DE'],['Hamburg',53.55,9.99,'train',0,'transfer','DE'],['Kopenhagen',55.67,12.56,'train',1,'transfer','DK'],['Stockholm',59.33,18.06,'bus',2,'stay','SE'],['Narvik',68.43,17.42,'car',1,'stop','NO'],['Bodø',67.28,14.4,'ferry',0,'transfer','NO'],['Moskenes',67.9,13.04,'local',4,'stay','NO'],['Reine',67.93,13.08,'bike',2,'stop','NO'],['Å i Lofoten',67.88,12.98,'walk',0,'stop','NO'],['Munkebu',67.95,12.95,'walk',0,'goal','NO']],['Pauline','Tom','Mia']),
g('sa','Südafrika 2027','2027-11-01','2027-11-14',[['Frankfurt',50.03,8.57,'flight',0,'start','DE'],['Kapstadt',-33.92,18.42,'car',5,'stay','ZA'],['Hermanus',-34.41,19.24,'car',3,'stop','ZA'],['Knysna',-34.03,23.04,'car',4,'goal','ZA']],['Pauline']),
g('ber','Berlin-Wochenende','2026-05-01','2026-05-03',[['Würzburg',49.8,9.93,'train',0,'start','DE'],['Berlin',52.52,13.4,'local',2,'stay','DE'],['Potsdam',52.39,13.06,'train',0,'goal','DE']],['Tom'])].slice(0,NN);render()})()"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,cs,rm in[(390,'light','no-preference'),(320,'dark','no-preference'),(1200,'light','no-preference'),(390,'dark','reduce')]:
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':780},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs,reduced_motion=rm).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);print(w,cs,rm)
        X=lambda c:h.evaluate('c=>X(c)',c);X('showTrips()');X(DATA.replace('NN','3'));h.wait_for_timeout(400);t=h.inner_text('#stOpen').replace('\n',' ').replace('\xa0',' ')
        ok('großer Knopf mit Kurzfassung','Kilometer' in t and '3 Reisen · 5 Länder · 38 Reisetage' in t and h.locator('#stOpen').bounding_box()['height']>110,t);ok('Statistik steht nicht mehr einfach da',not h.is_visible('.sgrid') and h.locator('#stats .patch').count()==0)
        a=h.evaluate("(()=>{const r=q=>document.querySelector(q).getBoundingClientRect(),R=document.createRange(),R2=document.createRange();R2.selectNodeContents(document.querySelector('.sbk'));R.selectNodeContents(document.querySelector('.sbm'));const t=R.getBoundingClientRect(),k=R2.getBoundingClientRect(),g=r('.sbr'),x=r('.sbg');return[t.right<=g.left||t.top>=g.bottom,k.right<=g.left||k.top+8>=g.bottom,t.right<=x.left||t.bottom<=x.top]})()");ok('im Knopf überlappt nichts',all(a),a)
        h.locator('#stOpen').scroll_into_view_if_needed();h.screenshot(path=O+f'stat_knopf_{w}_{cs}.png');X("store.set('nordwaerts-abz',abAll().map(b=>b.id))");h.click('#stOpen');h.wait_for_timeout(2200);t=h.inner_text('#stBody');n=X("[Math.round(statData().km),statData().R.map(x=>x[0]),statData().R.reduce((s,x)=>s+x[1].km,0)-statData().km]")
        ok('Kilometer hochgezählt bis zum richtigen Wert',h.inner_text('#stKm').replace('.','')==str(n[0]) and abs(n[2])<1,n);ok('je Verkehrsmittel eine Bahn, längste zuerst',h.locator('.lane').count()==8 and n[1][:2]==['flight','train'])
        W=h.evaluate("[...document.querySelectorAll('.lnf')].map(e=>e.offsetWidth)");ok('Bahnen fahren bis zum Anteil',W==sorted(W,reverse=True) and W[0]>200 and W[-1]==38,W)
        ok('Reisetyp, CO2, Rekorde, Begleiter',all(x in t for x in('Überflieger','mehr CO₂','Fähren sind nicht dabei','Längste Fahrt','Am weitesten vom Start entfernt','Knysna','Südlichster Punkt','° S','Pauline','Deine Länder','gereist')))
        co=X("(()=>{const D=statData();return[D.co/1000,D.R.filter(x=>x[0]in CO2).reduce((s,[m,x])=>s+x.km*CO2[m],0)/1000]})()");ok('CO2 stimmt',abs(co[0]-co[1])<.5,co)
        k=[h.evaluate(LUM,q) for q in([['.svgl','.sth'],['.strav','.sth'],['.srec small','.sc'],['.lnh span','.sc'],['.lane small','.sc'],['.styp p','.sc']])];ok('gut lesbar',min(k)>=4.4,[round(x,1) for x in k])
        ok('nichts läuft aus dem Bild',h.evaluate("document.documentElement.scrollWidth<=innerWidth&&(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('#stDlg .box'))"));h.screenshot(path=O+f'stat_{w}_{cs}.png')
        h.click('[data-sfo=y]');h.wait_for_timeout(200);h.click('[data-sfy="2026"]');h.wait_for_timeout(1300);t=h.inner_text('#stBody');ok('Jahreswahl','Schienenfan' in t and 'weniger CO₂' in t and 'Alles schon gereist' in t and h.locator('.lane').count()==2 and 'Vergleich' not in t.split('Rekorde')[1],h.inner_text('.strav'))
        ok('Knopf zeigt weiter alle Jahre','3 Reisen' in h.inner_text('#stOpen').replace('\xa0',' '));h.evaluate("window.__n=0;new MutationObserver(()=>window.__n++).observe(document.getElementById('stBody'),{childList:true})");X('renderStats()');h.wait_for_timeout(100);ok('Abgleich zeichnet nicht unnötig neu',h.evaluate('window.__n')==0)
        h.keyboard.press('Escape');h.wait_for_timeout(150);ok('Escape schließt',h.locator('#stDlg.show').count()==0);X(DATA.replace('NN','1'));h.wait_for_timeout(200);h.click('#stOpen');h.wait_for_timeout(1300);t=h.inner_text('#stBody');ok('eine Reise: kein Vergleich, keine Jahreswahl','Reisen im Vergleich' not in t and h.locator('#stBody [data-sfo=y]').count()==0 and h.locator('#stBody [data-sfo=t]').count()==0 and 'Alles noch in Planung' in t);h.click('[data-dx=stDlg]')
        X("T.trips[0].stops=[];T.trips[0].crew=[];renderStats()");h.click('#stOpen');h.wait_for_timeout(300);t=h.inner_text('#stBody');ok('leere Reise ohne Fehler','NaN' not in t and 'undefined' not in t and 'Infinity' not in t,t.replace('\n',' ')[:200]);h.context.close()
    b.close()
print(bad);srv.shutdown()
