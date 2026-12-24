import os,sys
sys.path.insert(0,'.')
# Felder auf der Karte: mehrere Halte an einer Stelle, hell und dunkel, lange Listen
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8859);B='http://127.0.0.1:8859/';bad=[];O=os.environ.get('OUT','out')+'/'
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
LUM="q=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),L=v=>{c.clearRect(0,0,1,1);c.fillStyle=v;c.fillRect(0,0,1,1);return[...c.getImageData(0,0,1,1).data].slice(0,3).map(x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0)},e=document.querySelector(q),a=L(getComputedStyle(e).color),b=L(getComputedStyle(document.querySelector('.leaflet-popup-content-wrapper')).backgroundColor);return(Math.max(a,b)+.05)/(Math.min(a,b)+.05)}"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,hh,mob,cs in [(390,844,True,'dark'),(320,640,True,'light'),(1366,900,False,'light')]:
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700);print(w,cs)
        X=lambda c:h.evaluate('c=>X(c)',c)
        X("P.start='2027-08-10';P.end='2027-08-30';const V=[['Lofotr Viking Museum','museum','2027-08-20'],['Birger Eriksens vei','transfer','2027-08-25'],['Bodø ferjekai <b>','transfer','2027-08-25']];route().slice(0,3).forEach((s,i)=>{Object.assign(s,{name:V[i][0],role:V[i][1],arr:V[i][2],dep:V[i][2],lat:68.244,lng:13.752+i*.0001,u:1});delete s.geo});save()");h.wait_for_timeout(500);X("map.setView([68.244,13.752],9,{animate:false})");h.wait_for_timeout(500)
        auf=lambda:(X("(()=>{let m;stopL.eachLayer(l=>{if(l.getPopup&&l.getPopup())m=m||l});m.openPopup()})()"),h.wait_for_timeout(700))
        auf();t=h.inner_text('.gpop').replace('\n',' ');ok('drei Halte mit Art und Datum','3 Halte hier' in t and 'Lofotr Viking Museum' in t and 'Museum · Fr., 20.08.' in t and '<b>' in t,t)
        k=[h.evaluate(LUM,q) for q in('.gph','.gpl .tx','.gpl small','.leaflet-popup-close-button')];ok('gut lesbar',min(k)>=4.4,[round(x,1) for x in k])
        r=h.evaluate("(()=>{const m=document.querySelector('#map').getBoundingClientRect(),p=document.querySelector('.leaflet-popup-content-wrapper').getBoundingClientRect(),c=document.querySelector('.leaflet-popup-close-button').getBoundingClientRect(),g=document.querySelector('.gph'),q=document.createRange();q.selectNodeContents(g);return[p.left>=m.left,p.right<=m.right,p.top>=m.top,q.getBoundingClientRect().right<=c.left,document.querySelector('.gpl').scrollWidth<=document.querySelector('.gpl').clientWidth]})()");ok('passt in die Karte, Kreuz frei',all(r),r);h.locator('#map').screenshot(path=O+f'halte_{w}.png')
        FREI="(()=>{const p=document.querySelector('.leaflet-popup-content-wrapper').getBoundingClientRect();return[...document.querySelectorAll('#pinBtn,#blindBtn,#sMag,#undoBtn,.leaflet-control-zoom,#fsBtn')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>p.left&&r.left<p.right&&r.bottom>p.top&&r.top<p.bottom}).map(e=>e.id||e.className)})()"
        v=h.evaluate(FREI);ok('kein Kartenknopf liegt darüber',not v,v)
        h.locator('.gpl button').nth(1).click();h.wait_for_timeout(500);ok('Antippen öffnet den Halt','Birger Eriksens vei' in h.inner_text('#sheet h2') and h.locator('.gpop').count()==0);X("closeSheet()")
        X("route().forEach((s,i)=>{s.name='Bodø';s.lat=68.244;s.lng=13.752+i*.0001;s.u=2});save()");h.wait_for_timeout(500);auf();ok('viele Halte: Liste scrollt, gleicher Name nur einmal',h.evaluate("(()=>{const l=document.querySelector('.gpl');return l.scrollHeight>l.clientHeight&&l.children.length===8})()") and h.inner_text('.gpop').count('Bodø')==1);v=h.evaluate(FREI);ok('auch bei vielen Halten frei',not v,v);h.locator('#map').screenshot(path=O+f'halte_viele_{w}.png')
        q=h.evaluate("(()=>{const a=document.querySelector('.leaflet-control-attribution'),r=a.getBoundingClientRect(),l=document.querySelector('#lyrBtn').getBoundingClientRect();return[a.innerText,r.height,r.bottom>l.top&&r.top<l.bottom&&r.left<l.right]})()");ok('Quellenangabe klein, einzeilig, frei','Esri' in q[0] and 'Leaflet' not in q[0] and q[1]<20 and not q[2],q)
        X("map.closePopup();L.popup().setLatLng(map.getCenter()).setContent(poiPopup({id:'q',name:'Bakeri Lofoten',kind:'Bäckerei',cuisine:'',addr:'Storgata 1',hours:'Mo-Fr 8-16',web:'https://a.no',g:'food'})).openOn(map)");h.wait_for_timeout(600);k=[h.evaluate(LUM,q) for q in('.pp b','.pp .meta','.pp a')];ok('Lokale ebenso lesbar',min(k)>=4.4,[round(x,1) for x in k]);h.locator('#map').screenshot(path=O+f'halte_lokal_{w}.png')
        h.context.close()
    b.close()
print(bad);srv.shutdown()
