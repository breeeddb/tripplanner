import os,sys
sys.path.insert(0,'.')
# Reiter: Zahlen-Felder verdecken weder Symbol noch Namen, auch nicht beim Nachbarn
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8853);B='http://127.0.0.1:8853/';bad=[];O=os.environ.get('OUT','out')+'/'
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
JS="""()=>{const o=[],nav=document.querySelector('#tabs'),B=[...nav.querySelectorAll('button')].filter(b=>!b.hidden),r=e=>e.getBoundingClientRect(),hit=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5;
 const rg=e=>{const q=document.createRange();q.selectNodeContents(e);return q.getBoundingClientRect()};
 for(const b of B)for(const z of b.querySelectorAll('small>*')){const a=r(z);for(const c of B){if(hit(a,r(c.querySelector('.ti'))))o.push(b.dataset.tab+' verdeckt Symbol '+c.dataset.tab);if(hit(a,rg(c.querySelector('.ti~span'))))o.push(b.dataset.tab+' verdeckt Namen '+c.dataset.tab)}
  if(a.left<r(nav).left||a.right>r(nav).right||a.top<r(nav).top)o.push(b.dataset.tab+' ragt aus der Leiste')}
 for(const b of B){const s=b.querySelector('.ti~span');if(s.scrollWidth>s.clientWidth+1)o.push('Name gekürzt '+b.dataset.tab)}return o}"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,hh,mob,cs,pn in [(390,844,True,'dark',0),(360,740,True,'light',0),(320,640,True,'dark',0),(768,1024,True,'light',0),(1366,800,False,'dark',0),(1600,900,False,'light',760)]:
        for k in list(S.DB):S.DB.pop(k)
        h=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:200]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(600)
        h.evaluate('c=>X(c)',"P.crew=['A','B','C','D','E'];P.pack=cleanTrip({pack:[...Array(36)].map((_,i)=>({id:'k'+i,text:'Sache '+i,whos:i<12?['?']:[]}))}).pack;P.polls=[{id:'q1',q:'Was?',opts:['A','B'],until:'',closed:false,who:'x',at:Date.now()}];P.comments=[...Array(12)].map((_,i)=>({id:'n'+i,t:'#note',title:'N'+i,text:'x',at:i+1,who:'A',links:[],ord:i}));P.meals=[...Array(3)].map((_,i)=>cleanMeal({id:'v'+i,day:'2027-07-0'+(i+1),slot:'d',sug:true,dish:'x'}));save()")
        if pn:h.evaluate("document.querySelector('.app').style.setProperty('--pw','%dpx')"%pn)
        h.wait_for_timeout(500);e=h.evaluate(JS);ok(f'{w} px {cs}',not e,e);print('      ',h.evaluate("[...document.querySelectorAll('#tabs small')].map(s=>s.innerText.replace(/\\n/g,' ')).filter(Boolean)"),h.evaluate("Math.round(document.querySelector('#tabs').offsetHeight)"));h.locator('#tabs').screenshot(path=O+f'reiter_{w}.png')
        if w in(390,320):
            h.evaluate('c=>X(c)',"P.mealsOn=false;save()");h.wait_for_timeout(300);S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};f=b.new_context(viewport={'width':w,'height':hh},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme='light').new_page();f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1700);f.evaluate("X(\"setMe('A')\")");f.wait_for_timeout(500);e=f.evaluate(JS);ok(f'{w} px Crew ohne Essen',not e,e);f.evaluate("document.querySelectorAll('.dlg.show,.toast').forEach(d=>d.classList.remove('show'))");f.locator('#tabs').screenshot(path=O+f'reiter_crew_{w}.png');f.context.close()
        h.context.close()
    b.close()
print(bad);srv.shutdown()
