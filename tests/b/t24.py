import os
import sys,json
sys.path.insert(0,'.')
from fragen import ja
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8811);B='http://127.0.0.1:8811/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
PL={'münchen':('München Hbf',48.1402,11.5586),'nürnberg':('Nürnberg Hbf',49.4456,11.0825),'köln':('Köln Hbf',50.9430,6.9589),'berlin':('Berlin Hbf',52.5251,13.3694)}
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
    h=b.new_context(viewport={'width':1280,'height':900},device_scale_factor=2).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim');h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1200)
    HX=lambda c:h.evaluate('c=>X(c)',c);HX(SET);h.click('[data-tab="route"]');h.wait_for_timeout(400)
    ok('aus: nur der Schalter',h.locator('#brBox .bwl').count()==0 and h.is_visible('#brOn') and not h.is_visible('#brBar') and not h.locator('.bask').count())
    h.check('#brOn');h.wait_for_timeout(500);ok('an: Übersicht mit allen vier',h.locator('.bwl>li').count()==4 and [v.get('splitOn') for k,v in DB.items() if k.count('/')==1]==[True])
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=lambda c,s:c.inner_text(s).replace('\n',' ').replace('\u00a0',' ')
    J={}
    for n in('Tom','Mia','Robin'):
        c=crew(b,url,n);c.click('[data-tab="route"]');c.wait_for_timeout(300);J[n]=c;c.evaluate("()=>{window.__ops=[];X(`{const o=FB.db.doc.bind(FB.db);FB.db.doc=p=>{const d=o(p);return{...d,set:x=>{window.__ops.push(['set',p,x.sug,x.byUid===UID()]);return d.set(x)},delete:()=>{window.__ops.push(['del',p]);return d.delete()}}}}`)}")
    t,m,r=J['Tom'],J['Mia'],J['Robin'];X=lambda c,q:c.evaluate('c=>X(c)',q)
    ok('Crew: eigene Zeile änderbar, fremde nicht',t.locator('#brBox [data-bfor$="|Tom"]').count()==2 and t.locator('#brBox [data-bfor]').count()==2)
    # Tom trägt Anreise mit Mia ein
    t.click('.bask [data-bfor="in|Tom"]');t.wait_for_timeout(300);ok('Fenster spricht Tom an',f(t,'#brT')=='Deine Anreise' and 'Wo startest du?' in f(t,'#brForm') and 'muss nichts bestätigen' in f(t,'#brSub') and t.locator('#brWho button').count()==3,f(t,'#brForm')[:200])
    t.click('#brOk');ok('ohne Ort: Hinweis',t.inner_text('#brErr')!='');addst(t,'Köln');addst(t,'Nürnberg');t.locator('[data-bmode]').first.select_option('bus');t.select_option('#brAt',index=1);t.locator('#brWho button',has_text='Mia').click();t.wait_for_timeout(200)
    ok('Satz erklärt den Weg',f(t,'#brSum')=='Du fährst mit dem Bus und dem Zug von Köln Hbf nach Hamburg und triffst dort am Mo., 16.08. die Gruppe.',f(t,'#brSum'));t.locator('#brDlg .box').screenshot(path=O+'br_dlg_crew.png')
    t.click('#brOk');t.wait_for_timeout(900)
    D=lambda:sorted((v['name'],v['sug'],v['bk'],tuple(v['bwho']),v['by']) for k,v in DB.items() if '/stops/' in k and v.get('br'))
    ok('gespeichert, wie die Regeln es der Crew erlauben',D()==[('Köln Hbf',True,'in',('Tom','Mia'),'Tom'),('Nürnberg Hbf',True,'in',('Tom','Mia'),'Tom')] and all(o[0]=='set' and o[2] is True and o[3] for o in t.evaluate("window.__ops").copy() if '/stops/' in o[1]),D())
    ok('Tom sieht seine Route',"Du startest in Köln Hbf und triffst die Gruppe in Hamburg." in f(t,'#brBar') and t.locator('.bsec').count()==1 and 'Deine Anreise' in f(t,'.bsec') and 'mit Mia' in f(t,'.bsec') and 'Würzburg' not in f(t,'#tl') and '1 Halt davor ohne dich' in f(t,'.bjoin') and t.locator('.bjc').count()==0,f(t,'#brBar'))
    ok('Tom: Halte und Kilometer seiner Route',f(t,'#kStops')=='7' and f(t,'#kKm')==X(t,KM+"('Tom')"),(f(t,'#kStops'),f(t,'#kKm')))
    ok('Tom: Kosten ohne die Fahrt davor','40,00' in f(t,'.costs') or '40 €' in f(t,'.costs'),f(t,'.costs'))
    h.wait_for_timeout(600);ok('Host muss nichts bestätigen und sieht es',h.locator('[data-bacc]').count()==0 and 'Tom und Mia kommen hier dazu' in f(h,'#tl') and 'ab Köln Hbf, dazu in Hamburg' in f(h,'#brBox') and f(h,'#kStops')=='6' and f(h,'#kSug')=='0',f(h,'#brBox')[:200])
    ok('Neuigkeit für den Host',any('Tom hat eine eigene Anreise eingetragen: ab Köln Hbf' in x for x in HX("newsOf(P,0).map(x=>x.txt)")))
    m.wait_for_timeout(400);ok('Mia sieht automatisch denselben Weg','Du startest in Köln Hbf' in f(m,'#brBar') and 'eingetragen von Tom' in f(m,'.bsec'),f(m,'.bsec'))
    ok('Robin: ganze Strecke, aber Hinweis am Halt','Du fährst die ganze Strecke mit der Gruppe.' in f(r,'#brBar') and 'Würzburg' in f(r,'#tl') and 'Tom und Mia kommen hier dazu' in f(r,'#tl') and f(r,'#kStops')=='6')
    # Mia ändert ihren Weg: eigene Fassung, Tom bleibt unberührt
    m.click('.bsec [data-bfor]');m.wait_for_timeout(300);ok('Mia bekommt Toms Weg als Vorlage',m.locator('#brList [data-bx]').count()==2 and not m.is_visible('#brRm'));m.locator('#brList [data-bx]').first.click();m.click('#brOk');m.wait_for_timeout(900);t.wait_for_timeout(500)
    ok('Mia hat ihren eigenen, Tom behält seinen','Du startest in Nürnberg Hbf' in f(m,'#brBar') and 'Du startest in Köln Hbf' in f(t,'#brBar') and 'mit Mia' not in f(t,'.bsec') and len(D())==3,D())
    # Abreise mit Zwischenstopp
    t.click('.bask [data-bfor="out|Tom"]');t.wait_for_timeout(300);addst(t,'München');addst(t,'Berlin');ok('Zwischenstopp landet vor dem Ziel',[x.split('\n')[0] for x in t.locator('#brList .nm').all_inner_texts()]==['Svolvær','Berlin Hbf','München Hbf'],t.locator('#brList .nm').all_inner_texts());t.select_option('#brAt',index=4);t.click('#brOk');t.wait_for_timeout(900)
    ok('Tom: beides im Satz','Du trennst dich in Narvik und fährst nach München Hbf.' in f(t,'#brBar') and t.locator('.bsec').count()==2 and 'Svolvær' not in f(t,'#tl'),f(t,'#brBar'));t.locator('#vRoute').screenshot(path=O+'br_tom.png')
    t.click('[data-bfoc=""]');t.wait_for_timeout(500);ok('Ganze Gruppe: gemeinsame Route mit Hinweisen','Würzburg' in f(t,'#tl') and 'Svolvær' in f(t,'#tl') and t.locator('.bsec').count()==0 and t.locator('.bjc').count()==3 and f(t,'#kStops')=='6',t.locator('.bjc').all_inner_texts())
    t.locator('.bjc',has_text='Mia').first.click();t.wait_for_timeout(500);ok('Hinweis antippen zeigt Mias Route','Mia startet in Nürnberg Hbf' in f(t,'#brBar') and 'Anreise von Mia' in f(t,'.bsec') and t.locator('.bsec [data-bfor]').count()==0,f(t,'#brBar'))
    t.locator('.brp button').first.click();t.wait_for_timeout(300)
    # Tage-Filter, Karte
    ok('Karte: nur der eigene Weg',t.locator('.pin.bp').count()==4,t.locator('.pin.bp').count())
    # „Auf der Karte“ und Antippen eines eigenen Halts: Karte kommt ins Bild und zeigt die Route
    Z="()=>{const r=document.getElementById('map').getBoundingClientRect();return r.top>-20&&r.bottom>200}"
    for w,hh in((390,844),(820,1100),(1280,900)):
        t.set_viewport_size({'width':w,'height':hh});X(t,"map.setView([0,0],3,{animate:false})");t.evaluate("document.getElementById('fitBtn').scrollIntoView({block:'center'})");t.wait_for_timeout(300);v0=t.evaluate(Z);t.click('#fitBtn');t.wait_for_timeout(1600)
        ok(f'{w} px: „Auf der Karte“ zeigt die eigene Route',t.evaluate(Z) and X(t,"brPts().every(p=>map.getBounds().contains([p.lat,p.lng]))"),('vorher sichtbar',v0))
    t.set_viewport_size({'width':390,'height':844});t.locator('[data-bst]').first.scroll_into_view_if_needed();t.wait_for_timeout(300);t.locator('[data-bst]').first.click();t.wait_for_timeout(1500);ok('Halt der Anreise antippen zeigt ihn auf der Karte',t.evaluate(Z) and X(t,"map.getBounds().contains([50.943,6.9589])"))
    # Tom löscht die Anreise wieder
    t.click('.bsec [data-bfor="in|Tom"]');t.wait_for_timeout(300);t.click('#brRm');ok('Rückfrage',ja(t)=='Doch mit der Gruppe?');t.wait_for_timeout(700);ok('Tom fährt wieder von Anfang an mit','Würzburg' in f(t,'#tl') and t.locator('.bask').count()==1 and not t.is_visible('#brDlg') and len([x for x in D() if x[4]=='Tom'])==2,D())
    # Früher vom Host bestätigter Weg (sug=false): ändern und löschen muss für die Crew weiter gehen
    HX("P.stops.filter(x=>x.br&&x.by==='Tom').forEach(x=>{x.sug=false;x.u=Date.now()});save()");h.wait_for_timeout(400);t.wait_for_timeout(700);t.evaluate("window.__ops.length=0")
    t.click('.bsec [data-bfor="out|Tom"]');t.wait_for_timeout(300);t.click('#brRm');ja(t);t.wait_for_timeout(700);op=[o for o in t.evaluate("window.__ops") if '/stops/' in o[1]];ps={o[1] for o in op}
    ok('bestätigten Weg löschen: erst als eigenen markieren, dann löschen',len(ps)==2 and all([o[0] for o in op if o[1]==p]==['set','del'] and [o for o in op if o[1]==p][0][2] is True for p in ps) and not [x for x in D() if x[4]=='Tom'],op)
    # Host trägt für Robin ein; Robin legt danach selbst an
    h.click('#brBox [data-bfor="out|Robin"]');h.wait_for_timeout(300);ok('Host-Fenster nennt Robin','für Robin' in f(h,'#brT') and 'Wohin fährt Robin?' in f(h,'#brForm'));addst(h,'Köln');h.select_option('#brAt',index=3);h.click('#brOk');h.wait_for_timeout(700);r.wait_for_timeout(700)
    ok('Host sieht gleich Robins Route','Robin trennt sich in Kiruna und fährt nach Köln Hbf.' in f(h,'#brBar') and 'eingetragen von Schmül' in f(r,'.bsec'),f(h,'#brBar'))
    r.click('.bsec [data-bfor]');r.wait_for_timeout(300);r.select_option('#brAt',index=2);r.click('#brOk');r.wait_for_timeout(900);h.wait_for_timeout(500);ok('Robins eigene Fassung zählt','Du trennst dich in Kopenhagen' in f(r,'#brBar') and 'Robin trennt sich in Kopenhagen' in f(h,'#brBar'),f(h,'#brBar'))
    # Host bearbeitet Mias Weg: Mia darf ihn weiter ändern
    h.click('#brBox [data-bfor="in|Mia"]');h.wait_for_timeout(300);h.select_option('#brAt',index=2);h.click('#brOk');h.wait_for_timeout(700);ok('Host ändert Mias Weg, er bleibt ihrer',[x for x in D() if x[4]=='Mia'][0][1] is True and len([x for x in D() if x[4]=='Mia'])==1)
    # Vorschlag für andere (alte Fassung der App) wartet weiter auf den Host
    HX("P.stops.push(...cleanTrip({stops:[{id:'alt1',name:'Ulm',lat:48.4,lng:10,mode:'train',role:'start',by:'Tom',byUid:'x',sug:true,br:'bAlt',bk:'in',bat:'r2',bwho:['Robin'],bo:0,u:3}]}).stops);save()");h.wait_for_timeout(500);ok('fremd eingetragener Weg wartet auf Zustimmung',h.locator('[data-bacc]').count()==1 and 'Du fährst' not in f(h,'#brBar'));h.click('[data-bacc]');h.wait_for_timeout(500);ok('übernommen',h.locator('[data-bacc]').count()==0 and 'ab Ulm, dazu in Kopenhagen' in f(h,'#brBox'))
    # Treffpunkt verschwindet, schmale Handys, ausschalten
    HX("drop('r2');save()");h.wait_for_timeout(500);ok('fehlender Treffpunkt wird gemeldet','Treffpunkt fehlt' in f(h,'#brBox'))
    for w in(320,390):
        m.set_viewport_size({'width':w,'height':800});m.wait_for_timeout(300);ok(f'{w} px: nichts läuft über',m.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.bwr,.bsec,.bjc,.bask button')].every(e=>e.getBoundingClientRect().right<=innerWidth&&e.scrollWidth<=e.clientWidth+1)"))
    h.uncheck('#brOn');h.wait_for_timeout(600);m.wait_for_timeout(600);ok('aus: alles weg, gemeinsame Route',not m.is_visible('#brBar') and m.inner_text('#brBox')=='' and m.locator('.pin.bp').count()==0 and m.locator('.bjc').count()==0 and 'Würzburg' in f(m,'#tl'))
    b.close()
print(bad,errs);srv.shutdown()
