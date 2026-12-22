import os,sys
sys.path.insert(0,'.')
# Suche: Knöpfe weichen aus, „In der Nähe suchen“ liefert Treffer; Handy: kein Auto-Fokus, keine blaue Tipp-Markierung; Abstimmungen im Crew-Reiter
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8847);B='http://127.0.0.1:8847/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'interpreter' in u or 'overpass' in u:return r.fulfill(status=200,json={'elements':[{'type':'node','id':i,'lat':57.4315+i*.0004,'lon':15.249,'tags':{'name':'Gasthaus %d'%i,'amenity':'restaurant'}} for i in range(1,4)]},headers={'access-control-allow-origin':'*'})
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,hh,mob in [(1366,800,0),(1024,768,0),(390,844,1),(844,390,1)]:
        h=b.new_context(viewport={'width':w,'height':hh},is_mobile=bool(mob),has_touch=bool(mob),device_scale_factor=2).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:200]));h.route('**/*',rt)
        X=lambda c:h.evaluate('c=>X(c)',c);T=lambda q:h.locator(q).first.tap() if mob else h.locator(q).first.click()
        h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300)
        (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(500);h.locator('.trip').first.click();h.wait_for_timeout(900);h.evaluate('scrollTo(0,0)');print(w,'x',hh)
        X("map.setView([57.432,15.249],15)");h.wait_for_timeout(1500)
        T('#sMag');h.wait_for_timeout(600)
        g=h.evaluate("()=>{const r=q=>document.querySelector(q).getBoundingClientRect(),s=r('#sbox'),b=[...document.querySelectorAll('.bar2 .pbtn')].filter(e=>e.offsetWidth&&getComputedStyle(e).visibility==='visible').map(e=>e.getBoundingClientRect());return{w:Math.round(s.width),n:b.length,over:b.filter(q=>q.left<s.right-1&&q.right>s.left&&q.top<s.bottom-1&&q.bottom>s.top).length,right:Math.round(s.right),zoom:Math.round(r('.leaflet-control-zoom').left)}}")
        ok('kein Knopf halb verdeckt',g['over']==0 and g['right']<=g['zoom'],g)
        if w==1366:ok('PC: Knöpfe bleiben sichtbar',g['n']>=2)
        h.screenshot(path=O+f'suche_{w}.png')
        T('#res [data-cat]');h.wait_for_timeout(1500)
        n=h.locator('#res button[data-k=hit]:visible').count();ok('In der Nähe suchen zeigt Treffer',n==3,n);h.screenshot(path=O+f'naehe_{w}.png')
        T('#res button[data-k=hit]');h.wait_for_timeout(1300);ok('Treffer öffnet Ort, Suche zu',h.locator('.leaflet-popup').count()==1 and not h.evaluate("document.getElementById('sbox').classList.contains('open')"))
        ok('Knöpfe wieder da',h.locator('#pinBtn').is_visible() and h.locator('#blindBtn').is_visible())
        X("map.closePopup();openForm({kind:'new',lat:57,lng:15,name:''})");h.wait_for_timeout(250);f=h.evaluate("document.activeElement.id");ok('Textcursor nur am PC automatisch',(f=='fName')==(not mob),f);h.click('#fNo')
        tap=h.evaluate("['#fsBtn','.leaflet-control-zoom-in','.leaflet-control-zoom-out','[data-tab=route]'].map(q=>getComputedStyle(document.querySelector(q)).webkitTapHighlightColor)");ok('keine blaue Tipp-Markierung',set(tap)=={'rgba(0, 0, 0, 0)'},set(tap))
        ok('Knopftext nicht markierbar',h.evaluate("getComputedStyle(document.querySelector('[data-tab=route]')).userSelect")=='none')
        X("P.polls=[{id:'q1',q:'Welches Hostel?',opts:['A','B'],until:'',closed:false,who:'x',at:Date.now()}];render()");h.evaluate("document.querySelector('[data-tab=route]').click()");h.wait_for_timeout(200);r=h.locator('.poll:visible').count();h.evaluate("document.querySelector('[data-tab=crew]').click()");h.wait_for_timeout(300);ok('Abstimmung im Crew-Reiter statt Route',r==0 and h.locator('.poll:visible').count()==1)
        if w in(390,1366):h.locator('#vCrew').screenshot(path=O+f'crew_poll_{w}.png')
        X("P.pack=cleanTrip({pack:[{id:'a',text:'Jacke',cat:'Kleidung'},{id:'b',text:'Zelt',cat:'Ausrüstung'}]}).pack;render()");h.evaluate("document.querySelector('[data-tab=pack]').click()");h.wait_for_timeout(300);h.evaluate("document.querySelector('#pFil [data-pf=Kleidung]').click()");an=h.evaluate("['zin','zout'].map(c=>{const e=document.querySelector('#pFil .'+c);return e&&getComputedStyle(e,'::before').animationName})");ok('Filter zoomt',an==['pfIn','pfOut'],an)
        if w==390:
            for k in range(3):h.locator('#pFil').screenshot(path=O+f'filter_{k}.png')
        h.context.close()
    b.close()
print(bad);srv.shutdown()
