import os,sys,json
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8842);B='http://127.0.0.1:8842/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,accept_downloads=True).new_page();setup(h)
    X=lambda c:h.evaluate('c=>X(c)',c)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800)
    # 1) Statistik pro Person
    X("showTrips()");h.wait_for_timeout(300)
    full=X("(()=>{const Q=myPart(T.trips[0]);return JSON.stringify([Q.S.length,Q.L.length,Q.own])})()")
    h.click('#stOpen');h.wait_for_timeout(1500);k0=h.inner_text('.sgrid')
    X("""(()=>{const t=T.trips[0],R=tStops(t);t.splitOn=true;t.stops.push({id:'bx1',name:'Berlin',lat:52.52,lng:13.40,mode:'train',br:'b1',bk:'out',bat:R[2].id,bwho:[nameIn(t)],bo:0,u:Date.now(),via:[],nights:0,order:99});renderStats()})()""")
    part=X("(()=>{const Q=myPart(T.trips[0]);return JSON.stringify([Q.S.length,Q.L.length,Q.own])})()")
    k1=h.inner_text('.sgrid');hint=h.is_visible('text=zählt nur deine Strecke')
    X("T.trips[0].stops[T.trips[0].stops.length-1].bwho=['Jemand anders'];renderStats()")
    other=X("(()=>{const Q=myPart(T.trips[0]);return JSON.stringify([Q.S.length,Q.L.length,Q.own])})()")
    X("T.trips[0].stops=T.trips[0].stops.filter(s=>s.id!=='bx1');T.trips[0].splitOn=false;renderStats()")
    print('Statistik ganz',full,'| mit eigener Abreise',part,'Hinweis',hint,'| Abreise von anderem',other)
    h.click('[data-dx=stDlg]');h.wait_for_timeout(200)
    print(' Kacheln vorher:',k0.replace('\n',' '));print(' Kacheln nachher:',k1.replace('\n',' '))
    # 2) Sicherung
    print('Sicherung-Box:',h.inner_text('#bkBox').replace('\n',' | '))
    with h.expect_download() as d:h.click('#bkSave')
    f=d.value.path();o=json.load(open(f));print('Datei',d.value.suggested_filename,'Trips',len(o['trips']),o['kind'])
    print('nachher:',h.inner_text('#bkBox').split('\n')[1])
    n0=X("T.trips.length");X("(()=>{const t=T.trips[0];T.trips=T.trips.filter(x=>x!==t);render()})()");h.wait_for_timeout(300)
    h.once('dialog',lambda dl:(print('Rückfrage:',dl.message.replace('\n',' / ')),dl.accept()))
    h.set_input_files('#bkLoad',f);h.wait_for_timeout(600);print('Trips vorher',n0,'nach Wiederherstellen',X("T.trips.length"))
    h.set_input_files('#bkLoad',f);h.wait_for_timeout(400);print('Zweites Laden:',h.inner_text('#toast'))
    h.evaluate("()=>X(\"store.set('nordwaerts-backup',Date.now()-40*864e5);T.trips[0].stops[0].u=Date.now();bkUi()\")");print('Erinnerung (alt):',h.is_visible('.bkbox.due'),h.inner_text('#bkBox').split('\n')[1])
    h.screenshot(path=O+'sicherung.png',full_page=True)
    # 3) Neu seit deinem letzten Besuch
    X("(()=>{const t=T.trips[0];lvAll()[t.id]=Date.now()-3600e3;t.comments.push({id:'cN1',t:'#note',who:'Robin',title:'Fähre gebucht',text:'x',at:Date.now()-60e3,byUid:'other'});t.stops.push({...tStops(t)[1],id:'sg1',name:'Aalborg',sug:true,by:'Robin',byUid:'other',u:Date.now()-30e3,order:50});t.comments.push({id:'cN3',t:'#note',who:nameIn(t),title:'Eigenes',text:'z',at:Date.now()-20e3,byUid:FB.uid});render()})()")
    h.wait_for_timeout(300);print('Karte:',h.locator('.trip .nw').first.inner_text() if h.locator('.trip .nw').count() else None)
    h.locator('.trip').first.click();h.wait_for_timeout(900)
    print('Banner:',h.inner_text('.banner.news').replace('\n',' | ') if h.locator('.banner.news').count() else None)
    h.screenshot(path=O+'neu_banner.png')
    h.click('[data-nwx]');print('ausgeblendet',h.locator('.banner.news').count()==0)
    X("showTrips()");h.wait_for_timeout(300);print('Karte nach Besuch:',h.locator('.trip .nw').count())
    h.context.close()
    # 4) Kopf am Computer
    h=b.new_context(viewport={'width':1366,'height':800}).new_page();setup(h)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(800)
    tops=h.evaluate("[...document.querySelectorAll('.mbtns .mbtn')].filter(e=>!e.hidden).map(e=>Math.round(e.getBoundingClientRect().top))")
    print('Kopf-Knöpfe in einer Zeile:',len(set(tops))==1,len(tops))
    h.locator('#tripStats').screenshot(path=O+'kopf_1366.png')
    b.close()
print(errs);srv.shutdown()
