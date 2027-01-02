# Ortssuche: Hausadressen bekommen Straße und Hausnummer als Namen, nicht den getippten Text (An-/Abreise, Karte, Kasse)
import os,sys,json
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8875);B='http://127.0.0.1:8875/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();H={'Access-Control-Allow-Origin':'*'}
F=[{'street':'Musterstraße','housenumber':'94','postcode':'79312','city':'Emmendingen','country':'Deutschland','osm_value':'house'},{'street':'Musterstraße','housenumber':'94a','postcode':'79100','city':'Freiburg','country':'Deutschland','osm_value':'house'},
   {'housenumber':'12','locality':'Kleindorf','country':'Deutschland','osm_value':'house'},{'name':'Emmendingen','city':'Emmendingen','country':'Deutschland','osm_value':'town'},{'city':'Würzburg','country':'Deutschland'}]
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'photon' in u and '/api' in u:return r.fulfill(status=200,content_type='application/json',headers=H,body=json.dumps({'features':[{'properties':p,'geometry':{'coordinates':[7.8+i/10,48.1]}} for i,p in enumerate(F)]}))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
Q='Musterstraße 94 emmen'
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,color_scheme='dark').new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1300);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(600)
    X=lambda c:h.evaluate('c=>X(c)',c);X("openTrip('lofoten')");h.wait_for_timeout(300);X("P.splitOn=true;openBrDlg(null,'in','Schmül')");h.wait_for_timeout(200);h.fill('#brQ',Q);h.wait_for_timeout(800)
    n=h.evaluate("[...document.querySelectorAll('#brRes [data-bhit]')].map(b=>[b.firstChild.textContent,b.querySelector('small').textContent])");ok('Treffer mit vollem Namen',[x[0] for x in n]==['Musterstraße 94','Musterstraße 94a','Kleindorf 12','Emmendingen','Würzburg'],n);ok('Ort steht dabei','79312 Emmendingen' in n[0][1] and '79100 Freiburg' in n[1][1] and n[3][1]=='Stadt · Deutschland');h.screenshot(path=O+'adresse_liste.png')
    h.locator('#brRes [data-bhit]').first.click();h.wait_for_timeout(300);t=h.inner_text('#brList');ok('oben steht die Adresse','Musterstraße 94' in t and 'emmen' not in t.replace('Emmendingen',''),t.replace('\n',' | '));ok('auch im Satz darunter','von Musterstraße 94 nach' in h.inner_text('#brDlg'));ok('Suchfeld leer',h.input_value('#brQ')=='');h.screenshot(path=O+'adresse_wahl.png')
    X("dlgOff('brDlg');BD=null");h.evaluate("q=>{document.getElementById('q').value=q}",Q);h.evaluate('q=>X("search("+JSON.stringify(q)+")")',Q);h.wait_for_timeout(600);t=h.evaluate("document.getElementById('res').textContent");ok('Kartensuche','Musterstraße 94' in t and Q not in t,t[:160])
    X("plList('x',[])");h.evaluate("q=>{const e=document.getElementById('plQ');e.value=q;e.dispatchEvent(new Event('input'))}",Q);h.wait_for_timeout(900);t=h.evaluate("document.getElementById('plList').textContent");ok('Kasse','Musterstraße 94' in t and '79312 Emmendingen' in t and Q not in t,t[:160])
    ok('Ersatzsuche: Hausnummer vorn wird gedreht',X("nomNm({display_name:'94, Musterstraße, Emmendingen'})")=='Musterstraße 94' and X("nomNm({display_name:'Lübeck, Deutschland'})")=='Lübeck' and X("nomNm({name:'Hbf',display_name:'x'})")=='Hbf')
    b.close()
print(bad);srv.shutdown()
