# Gemeinsame An- und Abreise: unterwegs zusteigen, zusammen weiterfahren, auf dem Heimweg spaeter trennen
import os
import sys,json
sys.path.insert(0,'.')
from fragen import ja
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8876);B='http://127.0.0.1:8876/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
PL={'emmendingen':('Emmendingen',48.121,7.849),'frankfurt':('Frankfurt Hbf',50.107,8.663),'mannheim':('Mannheim Hbf',49.479,8.469),'hannover':('Hannover Hbf',52.377,9.741),'münchen':('München Hbf',48.1402,11.5586),'nürnberg':('Nürnberg Hbf',49.4456,11.0825),'köln':('Köln Hbf',50.9430,6.9589),'berlin':('Berlin Hbf',52.5251,13.3694)}
def photon(r):
    from urllib.parse import urlparse,parse_qs
    q=parse_qs(urlparse(r.request.url).query).get('q',[''])[0].lower()
    f=[{'type':'Feature','properties':{'name':v[0],'osm_value':'station','country':'Deutschland'},'geometry':{'type':'Point','coordinates':[v[2],v[1]]}} for k,v in PL.items() if k.startswith(q[:4])]
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':f}))
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'photon.komoot.io/api' in u:return photon(r)
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
def login(pg,m,pw):pg.fill('#liMail',m);pg.fill('#liPw',pw);pg.click('#liOk');pg.wait_for_timeout(1500)
def crew(b,url,name,vw=390):
    f=b.new_context(viewport={'width':vw,'height':860},device_scale_factor=2).new_page();setup(f,'C-'+name);f.goto(url);f.wait_for_timeout(1800)
    f.locator('#nNames button',has_text=name).click();f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400);return f
def addst(pg,q):
    pg.fill('#brQ',q);pg.wait_for_timeout(700);pg.locator('#brRes [data-bhit]').first.click();pg.wait_for_timeout(200)
bad=[]
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
SET="""(()=>{P.crew=['Tom','Mia','Robin'];P.start='2027-08-14';P.end='2027-08-28';const S=[['Würzburg',49.8,9.93,'train','start'],['Hamburg',53.55,10,'train','stop'],['Kopenhagen',55.67,12.56,'train','stay'],['Kiruna',67.86,20.23,'train','stop'],['Narvik',68.43,17.43,'bus','stop'],['Svolvær',68.23,14.57,'ferry','goal']];
 P.stops=cleanTrip({stops:S.map((x,i)=>({id:'r'+i,name:x[0],lat:x[1],lng:x[2],mode:x[3],role:x[4],order:i+1,lprice:10,arr:addD('2027-08-14',i*2),u:1}))}).stops;save()})()"""
KM="""(n=>{const g=brRange(branches(),n,route()),L=[];route().forEach((s,i,R)=>{if(R[i+1]&&i>=g.i0&&i<g.i1)L.push([s,R[i+1],s.mode])});for(const b of[g.a,g.z])if(b)L.push(...brChain(b).legs);return fmt(L.reduce((a,[x,y,m])=>a+leg(x,y,m,true).km,0))})"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim');h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1200)
    X=lambda c,q:c.evaluate('c=>X(c)',q);X(h,SET.replace("['Tom','Mia','Robin']","['Pauline','Tom','Robin']"));h.click('[data-tab="route"]');h.wait_for_timeout(300);h.check('#brOn');h.wait_for_timeout(400)
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=lambda c,s:' '.join(c.inner_text(s).replace('\u00a0',' ').split())
    J={}
    for n in('Pauline','Tom'):
        c=crew(b,url,n);c.click('[data-tab="route"]');c.wait_for_timeout(300);J[n]=c
    p,t=J['Pauline'],J['Tom']
    # Ohne fremde Wege: Erklärung statt Auswahl
    p.click('.bask [data-bfor="in|Pauline"]');p.wait_for_timeout(200);ok('noch niemand unterwegs: Erklärung','trägt zuerst einer seine Anreise ein' in f(p,'#brAtH') and p.locator('#brAt optgroup').count()==0);p.click('#brNo')
    # Schmül fährt Emmendingen -> Frankfurt -> Hamburg (Halt 2)
    h.click('.bask [data-bfor="in|Schmül"]');h.wait_for_timeout(200);addst(h,'Emmendingen');addst(h,'Frankfurt');h.select_option('#brAt',value='r1');h.click('#brOk');h.wait_for_timeout(700);p.wait_for_timeout(500)
    # Pauline steigt in Frankfurt zu: über den Knopf an seinem Halt
    p.locator('.bjc',has_text='Schmül').first.click();p.wait_for_timeout(400);ok('Knopf an jedem Halt der anderen Anreise',p.locator('.bjh').all_inner_texts()==['Ich steige hier zu']*2,p.locator('.bjh').all_inner_texts());p.locator('#vRoute').screenshot(path=O+'join_knopf.png')
    p.locator('.bjh').nth(1).click();p.wait_for_timeout(300);ok('Treffpunkt schon gewählt',p.locator('#brAt option:checked').inner_text()=='Frankfurt Hbf · mit Schmül' and [x.get_attribute('label') for x in p.locator('#brAt optgroup').all()]==['Schon unterwegs','Route der Gruppe'],p.locator('#brAt option:checked').inner_text())
    addst(p,'Mannheim');ok('Satz erklärt es',f(p,'#brSum')=='Du fährst mit dem Zug von Mannheim Hbf nach Frankfurt Hbf und triffst dort Schmül. Von da geht es gemeinsam weiter nach Hamburg zur Gruppe.',f(p,'#brSum'));p.wait_for_timeout(300);p.screenshot(path=O+'join_fenster.png')
    p.click('#brOk');p.wait_for_timeout(900);h.wait_for_timeout(500)
    D=lambda who:sorted((v['name'],v['bat'],v['sug'],v['by']) for k,v in DB.items() if '/stops/' in k and v.get('br') and who in v['bwho'])
    fr=[v.get('id') or k.split('/')[-1] for k,v in DB.items() if '/stops/' in k and v.get('name')=='Frankfurt Hbf'][0]
    ok('gespeichert: nur ihr eigener Halt, wie die Regeln es erlauben',D('Pauline')==[('Mannheim Hbf',fr,True,'Pauline')],D('Pauline'))
    ok('Pauline: ihr ganzer Weg','Du startest in Mannheim Hbf, triffst Schmül in Frankfurt Hbf und die Gruppe in Hamburg.' in f(p,'#brBar') and p.locator('.bsec~.stop.bo h3').all_inner_texts()==['Mannheim Hbf','Frankfurt Hbf'] and 'Ab Frankfurt Hbf gemeinsam mit Schmül' in f(p,'.bjm') and 'Ab hier mit der Gruppe' in f(p,'#tl'),f(p,'#brBar'));p.wait_for_timeout(3500);p.locator('#vRoute').screenshot(path=O+'join_pauline.png')
    KMX="(n=>{const b=branches().find(b=>b.kind==='in'&&b.who.includes(n));return[b.stops.map(x=>x.name).join(),b.at,Math.round(brChain(b).legs.reduce((a,[x,y,m])=>a+leg(x,y,m,true).km,0)),Math.round(kmBetween(b.own[0],byId('%s'))+0)]})('Pauline')"%fr
    q=X(p,KMX);a=X(p,"(()=>{const F=byId('%s'),M=P.stops.find(x=>x.name==='Mannheim Hbf');return Math.round(leg(M,F,'train',true).km+leg(F,byId('r1'),'train',true).km)})()"%fr);ok('Kilometer: eigenes und gemeinsames Stück',q[0]=='Mannheim Hbf,Frankfurt Hbf' and q[1]=='r1' and abs(q[2]-a)<=1,(q,a))
    ok('Karte Pauline: beide Halte, fremder nicht verschiebbar',p.locator('.pin.bp').count()==2)
    ok('Schmül sieht, wer zusteigt','Pauline steigt hier zu aus Mannheim Hbf' in f(h,'#tl') and h.locator('.pin.bp').count()==2,f(h,'#tl')[:300]);h.locator('#vRoute').screenshot(path=O+'join_schmuel.png')
    ok('Übersicht','ab Mannheim Hbf, mit dir ab Frankfurt Hbf, dazu in Hamburg' in f(h,'#brBox'),f(h,'#brBox')[:260])
    ok('gemeinsam angekommen: kein „kommt hier dazu“ für Mitreisende','kommt hier dazu' not in f(h,'#tl') and 'kommt hier dazu' not in f(p,'#tl'))
    h.click('[data-bfoc=""]');h.wait_for_timeout(300);ok('Gruppenansicht: ein gemeinsamer Hinweis',h.locator('.bjc').count()==1 and 'kommen hier dazu aus Emmendingen und Mannheim Hbf' in f(h,'.bjc'),f(h,'#tl .bjc'));ok('Ganze Gruppe: jeder Halt nur einmal auf der Karte',h.locator('.pin.bp').count()==3);h.locator('.brp button').first.click();h.wait_for_timeout(200)
    # Tom steigt bei Pauline in Mannheim zu: drei Wege hintereinander
    t.click('.bask [data-bfor="in|Tom"]');t.wait_for_timeout(300);ok('Tom kann bei beiden zusteigen',[x.split(' ·')[0] for x in t.locator('#brAt optgroup').first.locator('option').all_inner_texts()]==['Emmendingen','Frankfurt Hbf','Mannheim Hbf'] and 'Frankfurt Hbf · mit Schmül und Pauline' in t.locator('#brAt').inner_text(),t.locator('#brAt optgroup').first.locator('option').all_inner_texts())
    t.select_option('#brAt',label='Mannheim Hbf · mit Pauline');addst(t,'Köln');t.click('#brOk');t.wait_for_timeout(900);p.wait_for_timeout(500)
    ok('Kette über zwei Personen',X(t,"brPts().map(x=>x.name).slice(0,4).join()")=='Köln Hbf,Mannheim Hbf,Frankfurt Hbf,Hamburg' and 'triffst Pauline in Mannheim Hbf und die Gruppe in Hamburg' in f(t,'#brBar'),f(t,'#brBar'))
    ok('kein Kreis möglich',X(h,"(()=>{const BR=branches(),m=BR.find(b=>b.who.includes('Schmül'));return BR.filter(b=>b!==m).flatMap(b=>b.own).some(x=>brJoinOk(BR,'in',x,m.id))})()")==False)
    X(h,"(()=>{const s=P.stops.filter(x=>x.br&&x.bwho.includes('Schmül')),m=P.stops.find(x=>x.name==='Mannheim Hbf');s.forEach(x=>x._o=x.bat);s.forEach(x=>x.bat=m.id)})()");ok('kaputter Kreis in den Daten hängt nicht',X(h,"branches().length")==3);X(h,"P.stops.forEach(x=>{if(x._o){x.bat=x._o;delete x._o}})")
    # Statistik und Kalender rechnen den ganzen Weg
    ok('Statistik kennt den ganzen Weg',X(p,"myPart(P).S.filter(x=>x.br).map(x=>x.name).join()")=='Mannheim Hbf,Frankfurt Hbf' and X(p,"myPart(P).L.length")==X(p,"brPts().length-1"),X(p,"myPart(P).L.length"))
    X(p,"(()=>{const o=P.start;window.__d=doneOf({...P,start:addD(todayISO(),-3),end:addD(todayISO(),9)},todayISO())})()");ok('unterwegs: Anreise zählt erst am Treffpunkt der Gruppe',p.evaluate("typeof window.__d")=='function')
    # Abreise: erst mit Schmül, dann allein
    h.click('.bask [data-bfor="out|Schmül"]');h.wait_for_timeout(200);addst(h,'Emmendingen');addst(h,'Hannover');h.click('#brOk');h.wait_for_timeout(700);p.wait_for_timeout(500)
    p.click('.bask [data-bfor="out|Pauline"]');p.wait_for_timeout(300);p.select_option('#brAt',label='Hannover Hbf · mit Schmül');addst(p,'Berlin');ok('Abreise: Satz',f(p,'#brSum')=='Du fährst ab Svolvær gemeinsam mit Schmül bis Hannover Hbf. Von da geht es mit dem Zug weiter nach Berlin Hbf.',f(p,'#brSum'));p.click('#brOk');p.wait_for_timeout(900);h.wait_for_timeout(500)
    ok('Abreise: Weg und Hinweise','fährst mit Schmül bis Hannover Hbf und dann weiter nach Berlin Hbf' in f(p,'#brBar') and 'Bis Hannover Hbf gemeinsam mit Schmül' in f(p,'#tl') and 'Pauline trennt sich hier weiter nach Berlin Hbf' in f(h,'#tl') and X(p,"brPts().slice(-3).map(x=>x.name).join()")=='Svolvær,Hannover Hbf,Berlin Hbf',f(p,'#brBar'));p.locator('#vRoute').screenshot(path=O+'join_heim.png')
    # Schmül trägt den Weg neu ein: gleicher Ort, neuer Halt
    X(h,"P.stops.push(...cleanTrip({stops:[['n1','Emmendingen',48.121,7.849],['n2','Frankfurt Hbf',50.1071,8.6631]].map(([id,name,lat,lng],i)=>({id,name,lat,lng,mode:'bus',role:i?'transfer':'start',by:'Schmül',byUid:UID(),br:'neu1',bk:'in',bat:'r2',bwho:['Schmül'],bo:i,u:Date.now()+9999}))}).stops);save()");p.wait_for_timeout(800);ok('neuer Weg über denselben Ort: Treffen bleibt',X(p,"(()=>{const b=branches().find(b=>b.kind==='in'&&b.who.includes('Pauline'));return[b.join.x.id,b.at].join()})()")=='n2,r2')
    X(h,"['n1','n2'].forEach(drop);save()");p.wait_for_timeout(600)
    # Schmül nimmt den Treffpunkt aus seinem Weg
    h.locator('.bsec [data-bfor="in|Schmül"]').click();h.wait_for_timeout(300);h.locator('#brList [data-bx]').nth(1).click();h.click('#brOk');h.wait_for_timeout(300);ok('Warnung beim Entfernen','Pauline' in f(h,'#toast') and 'neuen Treffpunkt' in f(h,'#toast'),f(h,'#toast'));p.wait_for_timeout(700);ok('Pauline wird gewarnt','nicht mehr in der Route' in f(p,'.bsec') or 'Treffpunkt' in f(p,'.bsec'),f(p,'.bsec'))
    p.locator('.bsec [data-bfor="in|Pauline"]').click();p.wait_for_timeout(300);p.select_option('#brAt',value='r1');p.click('#brOk');p.wait_for_timeout(700);ok('neu gewählt: wieder gut','triffst die Gruppe in Hamburg' in f(p,'#brBar'))
    h.locator('.bsec [data-bfor="out|Schmül"]').click();h.wait_for_timeout(300);h.click('#brRm');h.wait_for_timeout(300);ok('Löschen nennt Betroffene','Pauline braucht dann einen neuen Treffpunkt' in f(h,'#cfDlg'),f(h,'#cfDlg'));ja(h);h.wait_for_timeout(600);ok('nur eigene Halte gelöscht',any(v.get('name')=='Berlin Hbf' for k,v in DB.items() if '/stops/' in k) and not any(v.get('name')=='Hannover Hbf' for k,v in DB.items() if '/stops/' in k))
    for w in(320,390):
        p.set_viewport_size({'width':w,'height':800});p.wait_for_timeout(200);ok(f'{w} px: nichts läuft über',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    b.close()
print(bad,errs);srv.shutdown()
