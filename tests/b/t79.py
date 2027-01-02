# Punkt-Arten „Einstieg“ und „Ausstieg“: Auswahl, Karte, passendes Verkehrsmittel, Wetter, Buchung
import os,sys,json
from urllib.parse import urlparse,parse_qs
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8880);B='http://127.0.0.1:8880/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    b=pw.chromium.launch();h=b.new_context(viewport={'width':390,'height':844}).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1300);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(600)
    X=lambda c:h.evaluate('c=>X(c)',c);M=lambda:X("route().map(s=>s.role+':'+s.mode).join()")
    def add(n,la,lo,role,pos=None):
        X(f"openForm({{kind:'new',lat:{la},lng:{lo},name:'{n}'}})");h.wait_for_timeout(500);h.evaluate("r=>document.querySelector('#fRoles input[value='+r+']').click()",role)
        if pos:h.select_option('#fPos',value=pos)
        h.click('#fOk');h.wait_for_timeout(450);X('closeSheet()');h.wait_for_timeout(300)
    X("openTrip('lofoten');P.start='';P.end='';P.stops=cleanTrip({stops:[{id:'a',name:'Hütte',lat:67.932,lng:13.089,role:'stay',mode:'car',order:1,u:1}]}).stops;save()");h.wait_for_timeout(400)
    ok('zur Auswahl und in der Zeichenerklärung',h.evaluate("['geton','getoff'].every(r=>document.querySelector('#fRoles input[value='+r+']'))") and all(x in h.evaluate("document.getElementById('legendL').textContent") for x in('Einstieg','Ausstieg','Umstieg')))
    add('Haltestelle',67.934,13.085,'geton');ok('nah dran: zu Fuß hin, dann öffentlich',M()=='stay:walk,geton:local',M())
    add('Endstation',67.88,12.98,'getoff');ok('bis zum Ausstieg bleibt es öffentlich',M()=='stay:walk,geton:local,getoff:walk',M())
    add('Museum',67.8805,12.985,'museum');ok('danach kurzer Weg zu Fuß',M().startswith('stay:walk,geton:local,getoff:walk,museum'),M())
    X("byId('a').mode='car';route()[1].mode='bus';save()");pid=X("route()[1].id");add('Unterwegs',67.91,13.03,'getoff',pid);ok('mitten in einer Busfahrt: Bus bleibt bis dahin',M().startswith('stay:car,geton:bus,getoff:'),M())
    add('Weit weg',69.65,18.96,'stop');X("drop(route().find(s=>s.name==='Museum').id);save()");X("P.stops.filter(s=>s.name==='Unterwegs').forEach(s=>drop(s.id));save()")
    ok('reine Fahrpunkte: ohne Wetter, mit Übernachtung schon',X("isFahr({role:'geton'})&&isFahr({role:'getoff',nights:0})&&!isFahr({role:'getoff',nights:1})&&isFahr({role:'transfer',nights:1})&&!isFahr({role:'stop'})"))
    ok('Suchtreffer Haltestelle wird Einstieg, Bahnhof bleibt Umstieg',X("guessRole('bus_stop')")=='geton' and X("guessRole('tram_stop')")=='geton' and X("guessRole('station')")=='transfer')
    h.click('#tabs [data-tab=route]');h.wait_for_timeout(300);t=h.inner_text('#tl');ok('steht in der Route','Einstieg' in t and 'Ausstieg' in t)
    ok('gespeichert',sorted({v['role'] for k,v in S.DB.items() if '/stops/' in k and isinstance(v,dict) and str(v.get('role','')).startswith('get')})==['getoff','geton'])
    X("P.splitOn=true;openBrDlg(null,'in','Schmül');BD.items=[{name:'A',lat:50,lng:8},{name:'B',lat:51,lng:9}];brDraw()");h.wait_for_timeout(300);ok('auch bei An- und Abreise','Einstieg' in h.inner_text('#brList select[data-brole]') and 'Ausstieg' in h.inner_text('#brList select[data-brole]'))
    b.close()
print(bad);srv.shutdown()
