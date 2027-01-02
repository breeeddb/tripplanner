# Genauere Strecken: Kurven bleiben, Speicher bleibt klein, alte grobe Strecken werden nachgeladen, Ersatzdienste
import os,sys,json,math
from urllib.parse import urlparse,parse_qs
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8881);B='http://127.0.0.1:8881/';bad=[]
MOCK=open('mock.js').read();HD={'Access-Control-Allow-Origin':'*'};C=[];DOWN=set();FAR=[False]
def km(a,b):
    t=math.pi/180;x=math.sin((b[0]-a[0])*t/2)**2+math.cos(a[0]*t)*math.cos(b[0]*t)*math.sin((b[1]-a[1])*t/2)**2;return 12742*math.asin(math.sqrt(x))
def curvy(a,b,step=.03):
    """Dichte, kurvige Linie wie aus einem Routendienst: Gerade, weite Bögen, enge Kurven im Wechsel"""
    d=km(a,b);n=max(2,int(d/step));kx=111.32*math.cos(a[0]*math.pi/180);ux,uy=(b[1]-a[1])*kx/d,(b[0]-a[0])*111.32/d;o=[]
    for i in range(n+1):
        s=i/n*d;w=min(1,s/2,(d-s)/2);q=max(0,math.sin(s/23))**2;v=w*(2.2*math.sin(s/9)+q*(.5*math.sin(s/1.1)+.12*math.sin(s/.31)))
        o.append([round(a[0]+(b[0]-a[0])*i/n+v*ux/111.32,6),round(a[1]+(b[1]-a[1])*i/n-v*uy/kx,6)])
    return o,sum(km(o[i-1],o[i]) for i in range(1,len(o)))
def J(r,o,st=200):return r.fulfill(status=st,content_type='application/json',headers=HD,body=json.dumps(o))
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    for n in('project-osrm','routing.openstreetmap','brouter.de','interpreter'):
        if n in u:
            C.append(n)
            if n in DOWN:return r.abort()
    if '/route/v1/' in u:
        p=[tuple(map(float,x.split(',')))[::-1] for x in u.split('/driving/')[1].split('?')[0].split(';')];o,k=curvy(p[0],p[-1]);return J(r,{'routes':[{'distance':k*1000,'geometry':{'coordinates':[c[::-1] for c in o]}}]})
    if 'brouter.de' in u:
        p=[tuple(map(float,x.split(',')))[::-1] for x in parse_qs(urlparse(u).query)['lonlats'][0].split('|')]
        if FAR[0]=='kill':return r.fulfill(status=400,content_type='text/plain',headers=HD,body='operation killed by thread-priority-watchdog after 1 seconds')
        if FAR[0] and p[0][0]==50.0:return r.fulfill(status=200,content_type='text/plain',headers=HD,body='from-position not mapped in existing datafile')
        o,k=curvy(p[0],p[-1]);return J(r,{'features':[{'geometry':{'coordinates':[c[::-1] for c in o]},'properties':{'track-length':str(round(k*1000))}}]})
    if 'interpreter' in u:return J(r,{'elements':[{'type':'node','id':1,'lat':50.02,'lon':8.03,'tags':{'railway':'station'}}] if FAR[0] else []})
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
DEV="""(A,B)=>{/* größte Abweichung der Punkte A von der Linie B in m */const k=111320,c=Math.cos(A[0][0]*Math.PI/180)*k;let m=0,j=0;for(const p of A){let b=1e18;for(let i=Math.max(1,j-3);i<Math.min(B.length,j+60);i++){const ax=(B[i-1][1]-p[1])*c,ay=(B[i-1][0]-p[0])*k,dx=(B[i][1]-B[i-1][1])*c,dy=(B[i][0]-B[i-1][0])*k,l=dx*dx+dy*dy;let t=l?-(ax*dx+ay*dy)/l:0;t=t<0?0:t>1?1:t;const d=Math.hypot(ax+t*dx,ay+t*dy);if(d<b){b=d;j=i}}m=Math.max(m,b)}return m}"""
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_context(viewport={'width':390,'height':844}).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1300);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700)
    X=lambda c:h.evaluate('c=>X(c)',c)
    # 1. Verfahren für sich: Abweichung, Größe, Zeit
    ok('Schreibweise hin und zurück',X("JSON.stringify(decP(encP([[67.93212,13.08911],[-33.9,18.42001],[0,0],[-33.90001,-179.99999]])))")=='[[67.93212,13.08911],[-33.9,18.42001],[0,0],[-33.90001,-179.99999]]')
    for m,a,z,lim,sz in(('train',(48.0,7.85),(53.55,10.0),12,30),('car',(48.0,7.85),(48.9,9.2),7,16),('bike',(48.0,7.85),(48.3,8.1),5,8)):
        o,k=curvy(a,z);h.evaluate('o=>{window.Q=o}',o)
        r=h.evaluate("""m=>{const D="""+DEV+""",t=performance.now(),f=X('fine')(Q,m),ms=performance.now()-t,e=X('encP')(f),pl=X('plen'),st=Q.length/500,A=[];for(let i=0;i<Q.length;i+=st)A.push(Q[Math.floor(i)]);A.push(Q[Q.length-1]);return{n:Q.length,pts:f.length,kb:e.length/1024,ms,neu:D(Q,X('decP')(e)),alt:D(Q,A),kmAlt:pl(A),kmNeu:pl(f),altKb:A.length*18/1024}}""",m)
        print('   ',m,round(k),'km:',{x:round(y,1) for x,y in r.items()})
        ok(m+': höchstens wenige Meter daneben',r['neu']<=lim and r['neu']*(20 if m=='train' else 1.5)<r['alt']);ok(m+': Speicher bleibt klein',r['kb']<sz and r['pts']<=4000);ok(m+': Länge der Linie stimmt',abs(r['kmNeu']-k)<k*.005,round(k-r['kmAlt'],1));ok(m+': schnell',r['ms']<1500)
    # 2. Im Trip: alte, grobe Strecke wird beim Host nachgeladen und für alle gespeichert
    X("openTrip('lofoten');P.start='';P.end='';P.stops=cleanTrip({stops:[{id:'a',name:'Freiburg',lat:48,lng:7.85,role:'start',mode:'train',order:1,u:1},{id:'b',name:'Karlsruhe',lat:49,lng:8.4,role:'stop',mode:'car',order:2,u:1},{id:'c',name:'Ulm',lat:48.4,lng:9.99,role:'stop',mode:'train',order:3,u:1}]}).stops;(()=>{const R=route();R[0].geo={k:rkey(R[0],R[1],'train'),p:'48.00000,7.85000;48.50000,8.00000;49.00000,8.40000',km:120,ok:false}})();save()")
    h.wait_for_timeout(300);ok('bis dahin bleibt die alte Linie',X("leg(route()[0],route()[1],'train',true).pts.length")==3)
    h.wait_for_timeout(6500)
    g=X("route().map(s=>s.geo?{e:!!s.geo.e,n:s.geo.e?decP(s.geo.e).length:0,p:s.geo.p.split(';').length,km:s.geo.km,ok:s.geo.ok}:0)");print('   ',g)
    ok('alte Strecke ersetzt, neue genau',g[0]['e'] and g[0]['n']>100 and g[1]['e']);ok('grobe Fassung für ältere App-Versionen bleibt dabei',all(3<x['p']<=160 for x in g[:2]))
    D=[v for k,v in S.DB.items() if '/stops/' in k and isinstance(v,dict) and v.get('geo')];ok('liegt in der Datenbank, unter 60 KB je Halt',len(D)==2 and all(x['geo'].get('e') and len(json.dumps(x))<60000 for x in D),[len(json.dumps(x)) for x in D])
    n=len(C);h.reload();h.wait_for_timeout(1500);h.fill('#liMail','schmuel@example.com') if h.is_visible('#liMail') else 0;h.fill('#liPw','geheim') if h.is_visible('#liPw') else 0;h.click('#liOk') if h.is_visible('#liOk') else 0;h.wait_for_timeout(2500);X("openTrip('lofoten')");h.wait_for_timeout(2500);ok('danach keine weitere Abfrage',len([c for c in C[n:] if c!='interpreter'])==0,C[n:])
    ok('Linie nach Neuladen genau',X("leg(route()[0],route()[1],'train',true).pts.length")>100)
    # bestätigte Strecke, Dienst nennt ganz anderen Weg -> bleibt; Dienst weg -> bleibt
    X("RC[rkey(route()[0],route()[1],'train')]=undefined;delete RC[rkey(route()[0],route()[1],'train')];(()=>{const s=route()[0];s.geo={k:s.geo.k,p:'48.00000,7.85000;48.50000,8.00000;49.00000,8.40000',km:300,ok:true};save()})()");h.wait_for_timeout(4500)
    ok('bestätigte Strecke wird nicht gegen anderen Weg getauscht',X("route()[0].geo.km")==300)
    DOWN.update(['brouter.de','interpreter']);X("UPG.clear();delete RC[rkey(route()[0],route()[1],'train')];route()[0].geo.km=120;save()");h.wait_for_timeout(9500)
    ok('Dienst nicht erreichbar: alte Linie bleibt, kein Fehler',X("(()=>{const l=leg(route()[0],route()[1],'train',true);return l.real&&l.km===120&&!RC[l.k]})()"));DOWN.clear()
    # 3. Ersatzdienste
    DOWN.add('project-osrm');r=X("roadRoute([{lat:48,lng:8},{lat:48.1,lng:8.1}]).then(r=>r.pts.length)");ok('Straße: zweiter Dienst springt ein',r>100 and 'routing.openstreetmap' in C);DOWN.clear()
    r=X("localRoute([{lat:48,lng:8},{lat:48.1,lng:8.1}]).then(r=>[r.lt,r.pts.length])");ok('Nahverkehr ohne Gleise folgt der Straße',r[0]=='road' and r[1]>100,r)
    FAR[0]=True;r=X("brSeg({lat:50,lng:8},{lat:50.5,lng:8.5},'rail',0).then(r=>[r.pts.length,r.km,r.pts[0]+''])");ok('Punkt abseits der Schiene: nächster Bahnhof',r[0]>500 and r[2]=='50,8' and r[1]>60,r)
    FAR[0]='kill';r=X("brSeg({lat:48,lng:8},{lat:48.5,lng:8.5},'rail',0).then(r=>'?',e=>e.message)");ok('Dienst überlastet gilt nicht als „keine Strecke“','brouter 4' not in r and 'leer' not in r,r);FAR[0]=False
    r=X("plen([[48,8],[48.1,8.1]])");ok('Längenrechnung',abs(r-km((48,8),(48.1,8.1)))<.01)
    r=X("(()=>{for(let i=0;i<90;i++)RC['car|t'+i]={e:'x'.repeat(20000),km:1,ok:1,v:3};rcCap();const K=Object.keys(RC);return[K.length,K.includes('car|t89'),K.includes('car|t0')]})()");ok('Gerätespeicher begrenzt, neueste bleiben',r[0]<70 and r[1] and not r[2],r)
    b.close()
print(bad);srv.shutdown()
