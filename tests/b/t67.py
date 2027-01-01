import os,sys,json,random
from fractions import Fraction as Fr
sys.path.insert(0,'.')
# Reisekasse nachgerechnet: feste Szenarien über die Oberfläche (von Hand gerechnet) und Zufallsreisen gegen einen zweiten, unabhängigen Rechner
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8868);B='http://127.0.0.1:8868/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
FXJ=[{"date":"2026-12-23","base":"EUR","quote":"NOK","rate":10.6317},{"date":"2026-12-23","base":"EUR","quote":"HUF","rate":390.5}]
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'frankfurter' in u:return r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=json.dumps(FXJ))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
# ---- zweiter Rechner: Brüche statt Kommazahlen, kennt den Code der Seite nicht ----
def cent(c):
    x=Fr(str(c['amt']))/Fr(str(c['rate']))*100;return int(x+Fr(1,2))
def ideal(c):
    E=cent(c);sh=c.get('sh') or {}
    if sh:
        W=sum(Fr(str(v)) for v in sh.values());return {n:E*Fr(str(sh.get(n,0)))/W for n in c['fw']}
    return {n:Fr(E,len(c['fw'])) for n in c['fw']}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce').new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100)
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X=lambda c:h.evaluate('c=>X(c)',c)
    X("P.crew=['Robin','Pauline','Tom'];P.comments=P.comments.filter(c=>c.t!=='#exp');save()");h.wait_for_timeout(400);h.click('[data-tab=kasse]');h.wait_for_timeout(300)
    bal=lambda:dict(X('[...kBal(P)]'));N=['Schmül','Robin','Pauline','Tom']
    def neu(amt,payer='Schmül',ohne=(),cur='EUR',own=None,per=False):
        h.click('[data-knew]');h.wait_for_timeout(150);h.fill('#kaAmt',amt);h.select_option('#kaCur',cur);h.wait_for_timeout(300)
        h.click(f'#kaPay [data-kp="{payer}"]')
        for n in ohne:h.click(f'#kaFor [data-kf="{n}"]')
        if per:h.click('#kaPerS [data-kper="1"]')
        if own:
            h.check('#kaOwn')
            for n,v in own.items():h.fill(f'#kaShr [data-ks="{n}"]',v)
        h.click('#kaForm .ok');h.wait_for_timeout(350);e=h.inner_text('#kaErr') if h.is_visible('#kaDlg') else ''
        if e:h.click('#kaDlg [data-dx]')
        return e
    soll=dict.fromkeys(N,0)
    def pruef(name,**d):
        for n,v in d.items():soll[n]+=v
        s=bal();ok(name,all(abs(s[n]-soll[n])<=1 for n in N) and sum(s.values())==0,[f'{n} {s[n]/100:+.2f}' for n in N]);soll.update(s)
    neu('100');pruef('1 alle: 100 € von Schmül',Schmül=7500,Robin=-2500,Pauline=-2500,Tom=-2500)
    neu('60','Robin',['Tom']);pruef('2 Tom nicht dabei: 60 € von Robin',Robin=4000,Schmül=-2000,Pauline=-2000)
    neu('30','Pauline',['Schmül','Robin','Pauline']);pruef('3 nur für Tom, Zahlerin selbst nicht: 30 € von Pauline',Pauline=3000,Tom=-3000)
    neu('10','Tom',['Tom']);pruef('4 Zahler nicht dabei, geht nicht glatt auf: 10 € von Tom',Tom=1000,Schmül=-333,Robin=-333,Pauline=-333)
    neu('50','Schmül',own={'Schmül':'0','Robin':'30','Pauline':'20','Tom':'0'});pruef('5 einzeln: 50 € von Schmül, Robin 30, Pauline 20, zwei mit 0',Schmül=5000,Robin=-3000,Pauline=-2000)
    neu('318,95','Robin',['Schmül','Pauline'],cur='NOK');pruef('6 Kronen: 318,95 NOK = 30 €, Robin und Tom',Robin=1500,Tom=-1500)
    neu('12,50','Pauline',['Pauline'],per=True);pruef('7 pro Person 12,50 €, ohne Pauline',Pauline=3750,Schmül=-1250,Robin=-1250,Tom=-1250)
    neu('25','Schmül',['Robin','Pauline','Tom']);pruef('8 nur für sich selbst: ändert nichts')
    s=bal();ks=X('KST');d={n:s[n] for n in N}
    for a,z,v in ks:d[a]+=v;d[z]-=v
    ok('Überweisungen bringen alle auf 0',set(d.values())=={0} and len(ks)<=3 and all(s[a]<0<s[z] for a,z,v in ks),ks)
    h.screenshot(path=O+'t67.png',full_page=True)
    t=h.inner_text('#vKasse');ok('Anzeige passt zum Saldo',f"{abs(s['Schmül'])/100:.2f}".replace('.',',')+' €' in t.replace('\u00a0',' '))
    # Großes Feld: jeder sieht seine Überweisungen, an wen und von wem
    for n in N:
        X("me='%s';renderKasse()"%n);z=[x.replace('\u00a0',' ').split('\n') for x in h.locator('.kah .kwl li').all_inner_texts()];z=sorted([y for y in (q.strip() for q in ' '.join(x).split(' ')) if y] for x in z)
        w=sorted([('an '+b_ if a_==n else 'von '+a_)+f" {v/100:.2f} €".replace('.',',') for a_,b_,v in ks if n in(a_,b_)]);g=sorted(' '.join(x[x.index('an') if 'an' in x else x.index('von'):]) for x in z)
        ok(f'großes Feld für {n}',g==w and len(w)>0 and abs(sum(v if b_==n else -v for a_,b_,v in ks if n in(a_,b_)))==abs(s[n]),(g,w))
    X("me='Schmül';renderKasse()")
    for _ in range(len(ks)):
        X("(()=>{const i=0;payAsk(i);const f=CFN;CFN=null;dlgOff('cfDlg');f();return 1})()");h.wait_for_timeout(250)
    ok('alles als bezahlt markiert: alle auf 0',set(bal().values())=={0} and 'Alles ausgeglichen' in h.inner_text('#vKasse') and not h.locator('.kwl').count(),bal());soll.update(bal())
    neu('8','Tom',['Robin']);pruef('neue Ausgabe nach dem Ausgleich: nur sie ist offen',Tom=533,Schmül=-267,Pauline=-267)
    X("(()=>{const e=expsOf(P).filter(c=>c.k==='exp').find(c=>c.amt===60);openKa(e)})()");h.wait_for_timeout(200);h.click('#kaFor [data-kf="Pauline"]');h.click('#kaForm .ok');h.wait_for_timeout(350);pruef('nachträglich geändert: 60 € nur noch Schmül und Robin',Pauline=2000,Schmül=-1000,Robin=-1000)
    # Eingaben
    a=lambda x:X(f"parseP({json.dumps(x)})")
    ok('Beträge richtig gelesen',[a('1.200'),a('1.200,50'),a('12,5'),a('12.50'),a('1.234.567'),a('0,99')]==[1200,1200.5,12.5,12.5,1234567,.99],[a('1.200'),a('1.200,50'),a('12,5'),a('12.50'),a('1.234.567')])
    n0=len(X('expsOf(P)'));v=bal();e=neu('1.200.000','Robin',cur='HUF');g=1200000/390.5*100;w=bal();ok('großer Betrag in Forint nicht gekappt',abs((w['Robin']-v['Robin'])-g*3/4)<=1,(w['Robin']-v['Robin'],g*.75,e))
    # Crew ändert sich
    v=bal();X("P.crew=P.crew.filter(n=>n!=='Tom');save()");h.wait_for_timeout(300);w=bal();ok('Tom aus der Crew genommen: sein Stand bleibt',w==v,w)
    neu('30','Schmül');w2=bal();ok('danach zahlt Tom nicht mehr mit',w2['Tom']==w['Tom'] and w2['Robin']==w['Robin']-1000)
    X("renameIn(P,'Pauline','Tom');P.crew=['Robin','Tom'];save()");h.wait_for_timeout(300);w3=bal();ok('Umbenennen auf einen früheren Namen: die anderen zahlen gleich viel',abs(w3['Robin']-w2['Robin'])<=2 and abs(w3['Schmül']-w2['Schmül'])<=2 and sum(w3.values())==0,(w2,w3))
    # ---- Zufallsreisen ----
    R=random.Random(7);T=[]
    for i in range(3000):
        nn=['A','B','C','D','E','F','G','H'][:R.randint(2,8)];L=[]
        for j in range(R.randint(1,25)):
            if R.random()<.12:
                p,q=R.sample(nn,2);L.append(dict(id=f'p{i}x{j}',t='#exp',k='pay',amt=R.randint(1,20000)/100,cur='EUR',rate=1,payer=p,fw=[q]));continue
            fw=R.sample(nn,R.randint(1,len(nn)));cur=R.choice(['EUR','EUR','NOK','GBP','JPY']);rate={'EUR':1,'NOK':11.2431,'GBP':.8713,'JPY':163.27}[cur];sh={}
            if R.random()<.3:sh={n:R.randint(0,9000)/100 for n in fw};sh={n:v for n,v in sh.items() if v};fw=[n for n in fw if n in sh]
            if not fw:continue
            amt=round(sum(sh.values()),2) if sh else R.choice([R.randint(1,99999)/100,R.randint(1,9)/100,R.randint(1,3000)])
            L.append(dict(id=f'c{i}x{j}',t='#exp',k='exp',amt=amt,cur=cur,rate=rate,payer=R.choice(nn),fw=fw,sh=sh))
        T.append(dict(host='A',crew=nn[1:],comments=L))
    res=h.evaluate("T=>{window.__T=T;return X('window.__T.map(t=>{const c=cleanTrip(t);const b=kBal(c);return[[...b],kSettle(b),expsOf(c).map(e=>[kC(e),kShares(e)])]})')}",T)
    F=[];mx=0;ne=0
    for t,(bb,st,ex) in zip(T,res):
        bb=dict(bb);want=dict.fromkeys([t['host'],*t['crew']],0)
        if len(ex)!=len(t['comments']):F.append('Eintrag fehlt');continue
        for c,(E,sh) in zip(t['comments'],ex):
            ne+=1;I=ideal(c);sh=dict(sh)
            if E!=cent(c):F.append(('Umrechnung',c,E))
            if set(sh)!=set(c['fw']) or sum(sh.values())!=E or any(abs(sh[n]-I[n])>=1 for n in sh):F.append(('Anteil',c,sh))
            want[c['payer']]+=E
            for n in sh:want[n]-=sh[n]
        if want!=bb or sum(bb.values()):F.append(('Saldo',want,bb))
        z=dict(bb)
        for a_,b_,v in st:
            if v<=0 or a_==b_ or bb[a_]>=0 or bb[b_]<=0:F.append(('Richtung',st))
            z[a_]+=v;z[b_]-=v
        if any(z.values()) or len(st)>max(0,sum(1 for v in bb.values() if v)-1):F.append(('Ausgleich',bb,st))
    ok(f'3000 Zufallsreisen mit {ne} Einträgen: jeder Anteil, Saldo und Ausgleich stimmt',not F,F[:3])
    b.close()
print(bad);srv.shutdown()
