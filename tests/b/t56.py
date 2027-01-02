import os,sys
sys.path.insert(0,'.')
# Fenster auf dem Handy: Inhalt scrollt, der Hintergrund nicht. Reisekasse lässt sich pro Trip ausschalten.
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8857);B='http://127.0.0.1:8857/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    def seite(url,w=390,hh=844,mob=True,cs='light'):
        p=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();p.on('pageerror',lambda e:bad.append(str(e)[:200]));p.on('dialog',lambda d:d.accept());p.route('**/*',rt);p.goto(B+url);p.wait_for_timeout(1200)
        if 'host' in url:p.fill('#liMail','schmuel@example.com');p.fill('#liPw','geheim');p.click('#liOk');p.wait_for_timeout(1300)
        return p
    X=lambda p,c:p.evaluate('c=>X(c)',c)
    h=seite('host.html',1366,900,False);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X(h,"P.crew=['Robin','Pauline'];P.end='2020-01-02';P.start='2020-01-01';P.tasks=[];P.comments.push(cleanExp({id:'e1',k:'exp',who:me,ti:'Zelt',amt:30,cur:'EUR',payer:me,fw:[me,'Robin'],day:'2020-01-01',at:Date.now(),byUid:UID()}));save()");h.wait_for_timeout(500);S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    def crew(w,hh,cs):
        f=seite('index.html?trip=lofoten&k=GEHEIMGEHEIM12',w,hh,True,cs);f.wait_for_timeout(500);X(f,"setMe('Robin')");f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(400);return f
    def wisch(f,x,y,dy):
        c=f.context.new_cdp_session(f);c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for i in range(1,13):c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y+dy*i/12}]});f.wait_for_timeout(16)
        c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});f.wait_for_timeout(700)
    for w,hh,cs in [(390,844,'light'),(360,640,'dark')]:
        f=crew(w,hh,cs);print(w,hh);f.evaluate("window.scrollTo(0,120)");f.wait_for_timeout(200)
        kurz=lambda:f.evaluate("[Math.round(scrollY),Math.round(document.querySelector('#tdList').scrollTop+document.querySelector('#todoDlg .box').scrollTop)]")
        f.evaluate("document.querySelector('#todoBar').click()");f.wait_for_timeout(300);y0=kurz();r=f.locator('#todoDlg .box').bounding_box();wisch(f,w/2,r['y']+r['height']/2,-220);ok('kurze Liste: Hintergrund bleibt stehen',kurz()[0]==y0[0],(y0,kurz()))
        wisch(f,w/2,20,-200) if r['y']>40 else None;ok('auch neben dem Fenster',kurz()[0]==y0[0],kurz());f.evaluate("document.querySelector('#todoDlg').classList.remove('show')")
        X(f,"window.__t=todos;todos=()=>[...Array(25)].map((_,i)=>({ic:'?',t:'Aufgabe '+(i+1),s:'Eine kleine Beschreibung dazu.',act:'pack'}))");f.evaluate("document.querySelector('#todoBar').click()");f.wait_for_timeout(300);y0=kurz();wisch(f,w/2,hh/2,-260);v=kurz();ok('lange Liste scrollt, Hintergrund nicht',v[1]>120 and v[0]==y0[0],v)
        for _ in range(14):wisch(f,w/2,hh*.7,-hh*.5)
        v=kurz();z=f.locator('#todoDlg .dsx').bounding_box();t=f.locator('#tdT').bounding_box();ok('ganz unten: Hintergrund steht, letzte Aufgabe da',v[0]==y0[0] and 'Aufgabe 25' in f.locator('#tdList').inner_text() and f.evaluate("(()=>{const a=document.querySelector('#tdList').lastElementChild.getBoundingClientRect(),b=document.querySelector('#tdList').getBoundingClientRect();return a.bottom<=b.bottom+2})()"),v)
        ok('Überschrift und Schließen immer sichtbar',t['y']>=0 and z['y']+z['height']<=hh);f.screenshot(path=O+f'todo_liste_{w}.png');f.locator('#todoDlg .dsx').click();f.wait_for_timeout(200);wisch(f,w/2,hh*.7,-200);ok('danach scrollt die Seite wieder',kurz()[0]>y0[0],kurz());f.context.close()
    # andere Fenster
    g=seite('host.html',390,700);g.locator('.trip').first.click();g.wait_for_timeout(700);g.evaluate("window.scrollTo(0,60);document.querySelector('#setBtn').click()");g.wait_for_timeout(300);y=g.evaluate('scrollY');n=lambda:g.evaluate("document.querySelector('#tripDlg .box').scrollTop");wisch(g,195,450,-200);a=n()
    for _ in range(4):wisch(g,195,500,-300)
    ok('Trip-Einstellungen scrollen, Hintergrund nicht',a>50 and g.evaluate('scrollY')==y,(a,n(),y))
    # Kasse ausschalten
    ok('bestehender Trip: Kasse ist an',g.is_checked('#tKas') and h.is_visible('[data-tab=kasse]'));g.locator('#tKas').scroll_into_view_if_needed();g.screenshot(path=O+'kasse_schalter.png');f=crew(390,844,'light');ok('Crew hat Kasse und To-do dazu',f.is_visible('[data-tab=kasse]') and any('Reisekasse' in x for x in X(f,"todos().map(x=>x.t)")));f.click('[data-tab=kasse]')
    g.uncheck('#tKas');g.click('#tOk');g.wait_for_timeout(800);ok('gespeichert',S.DB['trips/lofoten'].get('kasseOn') is False)
    for n_,p in (('Host Handy',g),('Host PC',h),('Crew',f)):ok(n_+': Reiter ist weg',not p.is_visible('[data-tab=kasse]') and not p.is_visible('#vKasse') and X(p,"tab!=='kasse'"))
    f.wait_for_timeout(200);ok('Crew: kein To-do, keine Neuigkeit, kein Hinweis, keine Heute-Karte dazu',not any('Reisekasse' in x for x in X(f,"todos().map(x=>x.t)")) and not any('Zelt' in x for x in X(f,"newsOf(P,0).map(x=>x.txt)")) and 'Reisekasse' not in f.locator('#nowBx').text_content() and (f.click('[data-tab=info]'),f.wait_for_timeout(200),'Reisekasse' not in f.inner_text('#vInfo'))[2]);f.locator('#tabs').screenshot(path=O+'reiter_ohne_kasse.png')
    ok('Ausgaben bleiben gespeichert','trips/lofoten/comments/e1' in S.DB);h.click('#setBtn');h.wait_for_timeout(200);h.check('#tKas');h.click('#tOk');h.wait_for_timeout(700);ok('wieder an: alles noch da',f.is_visible('[data-tab=kasse]') and X(f,'expsOf(P).length')==1)
    h.click('#allTrips');h.wait_for_timeout(300);h.click('#newTrip');h.wait_for_timeout(200);ok('neuer Trip: Kasse erst mal aus',not h.is_checked('#tKas'));h.select_option('#tTpl','lofoten');ok('Vorlage übernimmt die Einstellung',h.is_checked('#tKas'));h.select_option('#tTpl','');h.fill('#tName','Ohne');h.fill('#tStart','2027-01-01');h.fill('#tEnd','2027-01-03');h.click('#tOk');h.wait_for_timeout(700);ok('neuer Trip ohne Kasse',X(h,'P.title')=='Ohne' and not h.is_visible('[data-tab=kasse]'))
    b.close()
print(bad);srv.shutdown()
