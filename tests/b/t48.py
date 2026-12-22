import os,sys
sys.path.insert(0,'.')
# Crew-Reiter zeigt laufende Abstimmungen (rot = eigene Stimme fehlt, blau = läuft); To-do-Karte der Crew
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8848);B='http://127.0.0.1:8848/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    h=b.new_page();h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    ok('ohne Abstimmung kein Hinweis',h.locator('#crewCount .pvb').count()==0)
    h.evaluate("X(\"P.crew=['Robin','Pauline'];P.polls=[{id:'q1',q:'Welches Hostel?',opts:['A','B'],until:'',closed:false,who:'x',at:Date.now()},{id:'q2',q:'Alt?',opts:['A','B'],until:'',closed:true,who:'x',at:1}];save()\")");h.wait_for_timeout(700)
    ok('Host sieht laufende Abstimmung schon im Route-Reiter',h.inner_text('#crewCount .pvb')=='1',h.get_attribute('#crewCount .pvb','title'))
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    for w,hh,mob,cs in [(390,844,True,'light'),(390,844,True,'dark'),(360,740,True,'light'),(1366,800,False,'light')]:
        f=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();f.on('pageerror',lambda e:bad.append(str(e)[:200]));f.route('**/*',rt)
        f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1600);f.evaluate("X(\"setMe('Robin')\")");f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(600);print(w,cs)
        ok('Stimme fehlt: rot',f.locator('#crewCount .pvb.miss').count()==1,f.get_attribute('#crewCount .pvb','title'))
        t=f.inner_text('#todoBar').replace('\n',' | ');ok('To-do-Karte',' offen' in t and 'Als Nächstes' in t,t)
        g=f.evaluate("()=>{const r=q=>document.querySelector(q).getBoundingClientRect(),c=r('#crewCount'),t=r('[data-tab=crew]'),n=r('#todoBar');return{rechts:Math.round(innerWidth-c.right),imReiter:c.left>t.left,hoehe:Math.round(n.height),sx:document.documentElement.scrollWidth-innerWidth}}");ok('nichts läuft aus dem Bild',g['rechts']>=0 and g['imReiter'] and g['sx']<=0 and g['hoehe']<=64,g)
        a=f.locator('#todoBar').bounding_box();c=f.locator('#tabs').bounding_box();f.screenshot(path=O+f'todo_{w}_{cs}.png',clip={'x':0,'y':a['y']-70,'width':min(w,450),'height':c['y']+c['height']-a['y']+80},full_page=True)
        f.click('#todoBar');f.wait_for_timeout(300);f.locator('[data-tdgo=poll]').click();f.wait_for_timeout(400);ok('To-do springt zur Abstimmung',f.locator('.poll:visible').count()==1)
        f.locator('.popt').first.click();f.wait_for_timeout(500);ok('nach dem Abstimmen blau',f.locator('#crewCount .pvb').count()==1 and f.locator('#crewCount .pvb.miss').count()==0);f.locator('#tabs').screenshot(path=O+f'crew_reiter_{w}_{cs}.png')
        f.evaluate("X('todos=()=>[];renderTodoBar()')");ok('alles erledigt','Alles erledigt' in f.inner_text('#todoBar'));f.locator('#todoBar').screenshot(path=O+f'todo_fertig_{w}_{cs}.png')
        f.context.close();[S.DB.pop(k) for k in list(S.DB) if '/votes/' in k]
    h.evaluate("X(\"P.polls.forEach(q=>q.closed=true);save()\")");h.wait_for_timeout(500);ok('beendet: Hinweis weg',h.locator('#crewCount .pvb').count()==0)
    b.close()
print(bad);srv.shutdown()
