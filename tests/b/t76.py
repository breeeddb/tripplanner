# Adresse und „Mit Google Maps hin“ bei Punkten: Detailkarte, Fenster, Popups; offline und ohne Treffer
import os,sys,json
from urllib.parse import urlparse,parse_qs
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8877);B='http://127.0.0.1:8877/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();HD={'Access-Control-Allow-Origin':'*'};N=[0];NET=[True]
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'photon' in u and '/reverse' in u and NET[0]:
        N[0]+=1;q=parse_qs(urlparse(u).query);la,lo=float(q['lat'][0]),float(q['lon'][0])
        if la<0:return r.fulfill(status=200,content_type='application/json',headers=HD,body='{"features":[]}')
        p={'street':'Musterstraße','housenumber':'3 <b>x</b>','postcode':'79312','city':'Emmendingen','country':'Deutschland','osm_key':'building'} if la<60 else {'name':'Reinebringen','county':'Moskenes','country':'Norwegen','osm_key':'natural'}
        return r.fulfill(status=200,content_type='application/json',headers=HD,body=json.dumps({'features':[{'properties':p,'geometry':{'coordinates':[lo+(.02 if la>60 else 0),la]}}]}))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,permissions=['clipboard-read','clipboard-write']).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1300);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(600)
    X=lambda c:h.evaluate('c=>X(c)',c);f=lambda s:' '.join(h.inner_text(s).replace('\xa0',' ').split())
    X("openTrip('lofoten')");h.wait_for_timeout(300)
    X("P.stops=cleanTrip({stops:[{id:'s1',name:'Start',lat:48.121,lng:7.849,order:1,role:'start',u:1},{id:'s2',name:'Gipfel',lat:67.93,lng:13.09,order:2,role:'hike',u:1},{id:'s3',name:'Im Meer',lat:-40.5,lng:-10.25,order:3,role:'stop',u:1}]}).stops;save();openSheet('s1')");h.wait_for_timeout(700)
    ok('Detailkarte: Adresse','Musterstraße 3 <b>x</b>' in f('#sheet .adr') and '79312 Emmendingen, Deutschland' in f('#sheet .adr') and h.locator('#sheet .adrt b b').count()==0,f('#sheet .adr'))
    a=h.locator('#sheet a.navb');ok('Knopf führt genau zum Punkt',a.get_attribute('href')=='https://www.google.com/maps/dir/?api=1&destination=48.12100,7.84900' and a.get_attribute('target')=='_blank' and a.bounding_box()['height']>=44);h.screenshot(path=O+'adr_karte.png')
    h.click('#sheet .adrc');h.wait_for_timeout(200);ok('kopieren',h.evaluate('navigator.clipboard.readText()')=='Musterstraße 3 <b>x</b>, 79312 Emmendingen, Deutschland',h.evaluate('navigator.clipboard.readText()'))
    X("openSheet('s2')");h.wait_for_timeout(900);ok('weit weg: „Nahe …“','Nahe Reinebringen' in f('#sheet .adr') and 'Moskenes, Norwegen' in f('#sheet .adr'),f('#sheet .adr'))
    X("openSheet('s3')");h.wait_for_timeout(900);ok('keine Adresse: Koordinaten',f('#sheet .adr')=='40,50000° S, 10,25000° W Keine Adresse gefunden',f('#sheet .adr'));n=N[0];X("openSheet('s1')");h.wait_for_timeout(600);ok('gemerkt, keine neue Abfrage',N[0]==n)
    X("const s=byId('s1');s.lat=48.2;s.u=Date.now();save()");h.wait_for_timeout(900);ok('verschoben: neue Abfrage',N[0]==n+1 and '48.20000' in h.get_attribute('#sheet a.navb','href'))
    ok('nichts davon in der Datenbank',not any('Musterstra' in json.dumps(v,ensure_ascii=False) for v in S.DB.values()))
    # neuen Punkt setzen
    X("closeSheet();openForm({kind:'new',lat:48.5,lng:8.1,name:''})");h.wait_for_timeout(800);ok('Fenster „Neuer Punkt“ zeigt die Adresse','Musterstraße 3' in f('#fAddr'));h.screenshot(path=O+'adr_fenster.png');X('closeForm()')
    # Popups: eigener Weg, Lokal, Suchtreffer, Ausgabe
    X("P.splitOn=true;P.stops.push(...cleanTrip({stops:[{id:'b1',name:'Mannheim',lat:49.48,lng:8.47,role:'start',mode:'train',by:'Schmül',br:'bx',bk:'in',bat:'s1',bwho:['Schmül'],bo:0,u:5}]}).stops);save()");h.wait_for_timeout(1200);X("map.setView([49.48,8.47],8,{animate:false});pinL.eachLayer(l=>{if(l.getPopup&&l.getPopup()&&String(l.getPopup().getContent()).includes('Mannheim'))l.openPopup()})");h.wait_for_timeout(900)
    G="(()=>{const q=e=>e.getBoundingClientRect(),p=q(document.querySelector('.leaflet-popup-content-wrapper'));return [...document.querySelectorAll('#pinBtn,#blindBtn,.leaflet-control-zoom,#fsBtn,#undoBtn')].filter(e=>{const b=q(e);return b.width&&!(b.right<=p.left||b.left>=p.right||b.bottom<=p.top||b.top>=p.bottom)}).map(e=>e.id||e.className)})()"
    h.wait_for_timeout(800);v=h.evaluate(G);ok('kein Kartenknopf liegt auf dem Popup',v==[],v)
    ok('Popup An-/Abreise','Musterstraße 3' in f('.leaflet-popup .adr') and '49.48000,8.47000' in h.get_attribute('.leaflet-popup a.navb','href'),f('.leaflet-popup'));h.screenshot(path=O+'adr_popup.png');X('map.closePopup()');h.wait_for_timeout(400)
    ok('Lokal: mit eigener Adresse keine zweite',X("(()=>{const q=poiPopup({id:'x',name:'Café',kind:'Café',addr:'Weg 1',lat:1,lng:2,web:'',hours:'',cuisine:''}),w=poiPopup({id:'x',name:'Café',kind:'Café',addr:'',lat:1,lng:2,web:'',hours:'',cuisine:''});return!q.includes('data-adr=')&&q.includes('navb')&&w.includes('data-adr=')})()"))
    X("P.comments.push({id:'e1',t:'@k',who:'Schmül',at:Date.now(),text:'x'});1");
    # offline: bekannte Adresse da, unbekannte mit Koordinaten, später Nachholen
    NET[0]=False;X("openSheet('s1')");h.wait_for_timeout(300);ok('offline: gemerkte Adresse','Musterstraße 3' in f('#sheet .adr'));X("byId('s2').lat=67.5;save();openSheet('s2')");h.wait_for_timeout(700);ok('offline: Koordinaten','67,50000° N' in f('#sheet .adr'),f('#sheet .adr'));NET[0]=True;X("closeSheet();openSheet('s2')");h.wait_for_timeout(900);ok('wieder online: nachgeholt','Nahe Reinebringen' in f('#sheet .adr'),f('#sheet .adr'))
    X("closeSheet();ADR={};adrTrip()");h.wait_for_timeout(2600);ok('ganze Reise im Voraus',X("Object.keys(ADR).length")>=3,X("Object.keys(ADR).length"))
    for w in(320,1200):
        h.set_viewport_size({'width':w,'height':800});X("openSheet('s1')");h.wait_for_timeout(300);ok(f'{w} px: nichts läuft über',h.evaluate("(e=>e.scrollWidth<=e.clientWidth+1)(document.getElementById('sheet'))&&document.documentElement.scrollWidth<=innerWidth"))
    b.close()
print(bad);srv.shutdown()
