import os,sys
sys.path.insert(0,'.')
# Alle Rückfragen im Design der App: keine grauen Browser-Fenster mehr, Löschen nur mit Halten, Abbrechen ändert nichts
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8872);B='http://127.0.0.1:8872/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    import json as J
    h.on('dialog',lambda d:(bad.append('Browser-Fenster: '+d.message[:80]),d.dismiss()))
    X("""(()=>{const u=UID();P.crew=['Tom','Mia'];P.start='2027-08-10';P.end='2027-08-20';P.mealsOn=true;P.cookOn=true;P.splitOn=true;
      const c=cleanTrip({comments:[{id:'no1',t:'#note',who:'Schmül',title:'Hotel Kiruna',text:'x',at:1}],polls:[{id:'po1',q:'Sauna?',opts:['Ja','Nein'],who:'Schmül',at:1}],votes:[{id:'v1',t:'poll:po1',v:0,who:'Tom',byUid:'t',at:1},{id:'v2',t:'poll:po1',v:1,who:'Mia',byUid:'m',at:1}],tasks:[{id:'ta1',title:'Zelt leihen',at:1}]});
      P.comments.push(...c.comments);P.polls.push(...c.polls);P.votes.push(...c.votes);P.tasks.push(...c.tasks);
      const r=route()[1];P.stops.push({...r,id:'vo1',name:'Vorschlag See',sug:true,order:null,by:'Tom',u:1});
      P.meals.push(cleanMeal({id:'m20270812d',day:'2027-08-12',slot:'d',kind:'cook',dish:'Nudeln',by:'Schmül'}),cleanMeal({id:'ms1',day:'2027-08-12',slot:'d',kind:'cook',dish:'Fisch',by:'Tom',sug:true}),cleanMeal({id:'ms2',day:'2027-08-13',slot:'d',kind:'cook',dish:'Pizza',by:'Mia',sug:true}));
      P.cohosts={'robin@example.com':0};P.coNames={'robin@example.com':'Robin'};P.find=cleanFind({on:true,from:'2027-08-01',to:'2027-08-31',len:5});P.free={Tom:cleanFree({y:['2027-08-05','2027-08-06','2027-08-07','2027-08-08','2027-08-09']})};save();render()})()""");h.wait_for_timeout(900)
    stand=lambda:X("JSON.stringify([P.stops.length,P.comments.length,P.polls.length,P.votes.length,P.tasks.length,P.meals.map(m=>m.id).sort(),Object.keys(P.cohosts),P.find&&P.find.on,P.start,P.end,T.trips.length])")
    def frage(n,auf,T_,halten,worte=(),bild=None):
        auf();h.wait_for_timeout(750);v0=stand();da=h.is_visible('#cfDlg');t=(h.inner_text('#cfT')+' | '+h.inner_text('#cfP').replace('\n',' ')) if da else '';hb=h.evaluate("document.getElementById('cfOk').classList.contains('hb')")
        vorn=da and h.evaluate("(()=>{const r=document.getElementById('cfOk').getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return!!e&&!!e.closest('#cfOk')&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth})()")
        ok(n+': Fenster im App-Stil',da and vorn and T_ in t and all(w in t for w in worte) and hb==halten,t)
        if bild:h.screenshot(path=O+f't71_{bild}.png')
        h.click('#cfDlg .no');h.wait_for_timeout(350);ok(n+': Abbrechen ändert nichts',stand()==v0 and not h.is_visible('#cfDlg'))
        auf();h.wait_for_timeout(750)
        if halten:
            h.click('#cfOk');h.wait_for_timeout(300);ok(n+': kurzes Tippen reicht nicht',stand()==v0)
            r=h.locator('#cfOk').bounding_box();h.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);h.mouse.down();h.wait_for_timeout(1300);h.mouse.up();h.wait_for_timeout(1700)
        else:h.click('#cfOk');h.wait_for_timeout(500)
        return v0
    def weg2(n,js):ok(n+': erledigt',X(js) and not h.is_visible('#cfDlg'))
    h.set_viewport_size({'width':390,'height':844});tab=lambda t:(X("tab='%s';render()"%t),h.wait_for_timeout(300));J1=lambda s:(lambda:h.evaluate("s=>{const e=document.querySelector(s);e.scrollIntoView({block:'center'});e.click()}",s))
    tab('notes');frage('Notiz',J1('[data-ndel="no1"]'),'Notiz löschen?',True,['Hotel Kiruna'],'notiz');weg2('Notiz',"!P.comments.some(c=>c.id==='no1')")
    tab('crew');sel=h.evaluate("!!document.querySelector('[data-pdel2=po1]')");tab('crew' if sel else 'info')
    frage('Abstimmung',J1('[data-pdel2="po1"]'),'Abstimmung löschen?',True,['Sauna?','2 Personen']);weg2('Abstimmung',"!P.polls.some(c=>c.id==='po1')&&!P.votes.some(v=>v.t==='poll:po1')")
    for t in('crew','info','route','pack'):
        tab(t)
        if h.evaluate("!!document.querySelector('[data-tkx]')"):break
    frage('Aufgabe',J1('[data-tkx]'),'Aufgabe löschen?',True,['Zelt leihen']);weg2('Aufgabe',"!P.tasks.some(c=>c.id==='ta1')")
    tab('crew');frage('Co-Host',J1('[data-cox]'),'Co-Host-Zugang entfernen?',False,['Robin']);weg2('Co-Host',"!Object.keys(P.cohosts).length")
    tab('meals');frage('Essen ersetzen',J1('[data-macc="ms1"]'),'Essen ersetzen?',False,['Nudeln','Fisch'],'essen');weg2('Essen ersetzen',"P.meals.filter(m=>m.day==='2027-08-12').map(m=>m.dish).join()==='Fisch'")
    frage('Essensvorschlag',J1('[data-mrej="ms2"]'),'Vorschlag verwerfen?',False,['Pizza']);weg2('Essensvorschlag',"!P.meals.some(m=>m.id==='ms2')")
    def sheet():X("openSheet('vo1')");h.wait_for_timeout(300);h.evaluate("document.querySelector('#sheet [data-rej]').click()")
    tab('route');frage('Vorschlag',sheet,'Vorschlag verwerfen?',False,['Vorschlag See','Tom'],'vorschlag');weg2('Vorschlag',"!P.stops.some(s=>s.id==='vo1')")
    pid=X("route()[2].id")
    def form():X("openForm({kind:'edit',src:byId('%s')})"%pid);h.wait_for_timeout(300);h.evaluate("document.getElementById('fDel').click()")
    def form2():
        if not h.is_visible('#dlg'):form()
        else:h.evaluate("document.getElementById('fDel').click()")
    frage('Punkt',form2,'Punkt löschen?',True,['für alle aus der Route'],'punkt');weg2('Punkt',"!byId('%s')"%pid);ok('Punkt: Formular ist zu',not h.is_visible('#dlg'))
    X("(()=>{const r=route()[1];P.stops.push(...cleanTrip({stops:[{id:'br1',name:'Köln',lat:50.9,lng:6.9,mode:'train',role:'start',by:'Tom',br:'B1',bk:'in',bat:r.id,bwho:['Tom'],bo:0,u:1}]}).stops);save()})()");h.wait_for_timeout(500)
    tab('route')
    def weg():
        if not h.is_visible('#brDlg'):J1('[data-bfor="in|Tom"]')();h.wait_for_timeout(400)
        h.evaluate("document.getElementById('brRm').click()")
    frage('Anreise',weg,'Anreise löschen?',True,['Tom']);weg2('Anreise',"!P.stops.some(s=>s.br)")
    def crew():
        if not h.is_visible('#tripDlg'):X("openTripDlg(P)");h.wait_for_timeout(300)
        h.evaluate("document.querySelectorAll('[data-tcx]')[1].click()")
    frage('Crew',crew,'Mia aus der Crew entfernen?',False,['Speichern']);ok('Crew: erst mit Speichern wirksam',X("P.crew.join()")=='Tom,Mia' and h.locator('[data-tcx]').count()==1);X("dlgOff('tripDlg')");h.wait_for_timeout(400)
    tab('crew')
    for t in('crew','info'):
        tab(t)
        if h.evaluate("!!document.querySelector('[data-fm=\"1\"]')"):break
    J1('[data-fm="1"]')();h.wait_for_timeout(300);frage('Zeitraum',J1('[data-ftake]'),'Zeitraum übernehmen?',False,['05.08.'],'zeitraum');weg2('Zeitraum',"P.start==='2027-08-05'&&!P.find.on")
    X("P.find={...P.find,on:true};save();render()");h.wait_for_timeout(300);frage('Terminsuche',J1('[data-fdend]'),'Terminsuche beenden?',False);weg2('Terminsuche',"!P.find.on")
    X("showTrips()");h.wait_for_timeout(400);S1=J.dumps({'app':'tripplanner','at':1798800000000,'trips':[{'id':'z1','title':'Alter Trip','stops':[]},{'id':'lofoten','title':'da','stops':[]}]})
    open('/tmp/sich71.json','w').write(S1);frage('Sicherung',lambda:h.set_input_files('#bkLoad','/tmp/sich71.json'),'1 Trip wiederherstellen?',False,['Alter Trip','2 Trips'],'sicherung');weg2('Sicherung',"T.trips.some(t=>t.id==='z1')&&T.trips.length===2")
    # Andere Reise geöffnet, während die Frage offen ist: nichts passiert
    X("openTrip('lofoten');P.tasks.push(...cleanTrip({tasks:[{id:'ta2',title:'Bleibt',at:1}]}).tasks);save()");X("askTrip({t:'x',p:'y',ok:'z'},()=>{window.__falsch=1});openTrip('z1');document.getElementById('cfOk').click()");h.wait_for_timeout(300);ok('andere Reise offen: nichts passiert',not h.evaluate("window.__falsch"))
    ok('im Code keine Browser-Fenster mehr',h.evaluate("![...document.scripts].some(s=>/[^a-zA-Z.](confirm|alert|prompt)\\(/.test(s.textContent))"))
    b.close()
print(bad);srv.shutdown()
