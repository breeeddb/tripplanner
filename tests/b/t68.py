import os,sys
sys.path.insert(0,'.')
# Kopfbereich im Trip: Zahlenfeld und Verkehrsmittel-Bahnen
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8869);B='http://127.0.0.1:8869/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    Z="""(()=>{const g=(id,S)=>cleanTrip({id,title:'Test',start:'2027-08-14',end:'2027-08-28',host:'Schmül',crew:['Tom'],stops:S.map((x,i)=>({id:id+i,name:x[0],lat:x[1],lng:x[2],mode:x[3],nights:x[4]||0,role:'stop',order:i+1,u:1}))});
    T.trips.push(g('k1',[['Würzburg',49.8,9.93,'train'],['Kopenhagen',55.67,12.56,'bus',1],['Stockholm',59.33,18.06,'car'],['Uppsala',59.86,17.64,'ferry'],['Gävle',60.67,17.14,'flight'],['Kiruna',67.86,20.23,'local'],['Kiruna Nord',67.87,20.24,'bike'],['Kiruna West',67.88,20.2,'walk'],['Kiruna See',67.881,20.201,'walk']]));openTrip('k1')})()"""
    X(Z);h.wait_for_timeout(500)
    for w,cs in((390,'light'),(320,'dark'),(1200,'light')):
        h.set_viewport_size({'width':w,'height':844});h.emulate_media(color_scheme=cs);h.wait_for_timeout(300)
        r=h.evaluate("""()=>{const q=s=>[...document.querySelectorAll(s)],b=e=>e.getBoundingClientRect(),m=b(document.getElementById('mast')),K=q('.kpis>div').filter(e=>!e.hidden),M=q('.mxs'),L=q('.mxl');
          return{k:K.length,m:M.length,l:L.length,breit:M.map(e=>Math.round(b(e).width)),ruhig:K.every(e=>Math.abs(b(e).top-b(K[0]).top)<1)&&M.every(e=>Math.abs(b(e).top-b(M[0]).top)<1),drin:[...K,...M,...L].every(e=>b(e).left>=m.left+8&&b(e).right<=m.right-8)&&document.documentElement.scrollWidth<=innerWidth,voll:K.every(e=>e.scrollWidth<=e.clientWidth+1),rund:M.every(e=>{const i=b(e.querySelector('.lni')),x=b(e);return i.width===24&&i.left>=x.left&&i.right<=x.right})}}""")
        ok(f'{w} px: Zahlen in einer Reihe, 8 Bahnen, nichts abgeschnitten',r['k']==4 and r['m']==r['l']==8 and r['ruhig'] and r['drin'] and r['voll'] and r['rund'] and min(r['breit'])>=(27 if w==320 else 30),r)
        h.locator('#mast').screenshot(path=O+f't68_{w}.png')
    h.set_viewport_size({'width':390,'height':844});ok('längste Bahn zuerst',r['breit']==sorted(r['breit'],reverse=True),r['breit'])
    ok('kurze Strecke ohne 0 km','unter 1 km' in h.inner_text('#mixl') or ' 0 km' not in h.inner_text('#mixl'),h.inner_text('#mixl').replace('\n',' '))
    X("(()=>{P.stops.push({...P.stops[2],id:'v1',sug:true,order:null,by:'Tom'});save()})()");h.wait_for_timeout(500);ok('ein Vorschlag wird gezählt, Einzahl',h.is_visible('#kSugW') and h.inner_text('#kSugW').split()==['1','Vorschlag'],h.inner_text('#kSugW'))
    h.click('#mtog');h.wait_for_timeout(900);ok('eingeklappt: Zahlen und Bahnen weg',not h.is_visible('#mix') and h.locator('#mast').bounding_box()['height']<130);h.click('#mtog');h.wait_for_timeout(900);ok('wieder ausgeklappt',h.is_visible('#mix'))
    X("(()=>{T.trips.push(cleanTrip({id:'k2',title:'Leer',host:'Schmül'}));openTrip('k2')})()");h.wait_for_timeout(500);ok('leerer Trip: keine leere Leiste',not h.is_visible('#mix') and not h.is_visible('#mixl') and h.inner_text('#kStops')=='0')
    b.close()
print(bad);srv.shutdown()
