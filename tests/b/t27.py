import os
import sys,json,re,time,random
sys.path.insert(0,'.')
from srv import start,DB
from urllib.parse import unquote_plus
from playwright.sync_api import sync_playwright
srv=start(8814);B='http://127.0.0.1:8814/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();REQ=[]
def ovp(r):
    body=unquote_plus(r.request.post_data or '')
    m=re.search(r'\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',body)
    if not m or 'restaurant' not in body:return r.fulfill(status=200,content_type='application/json',body='{"elements":[]}')
    s,w,n,e=map(float,m.groups())
    REQ.append((round(s,3),round(w,3),round(n,3),round(e,3)))
    rnd=random.Random(hash((s,w)));els=[]
    kinds=[('amenity','restaurant'),('amenity','cafe'),('shop','supermarket'),('tourism','museum'),('amenity','toilets'),('tourism','hotel')]
    for i in range(int((n-s)*(e-w)*120000)):
        k=kinds[i%6];els.append({'type':'node','id':int(abs(s*1e5))*100000+i+int(abs(w*1e3)),'lat':s+rnd.random()*(n-s),'lon':w+rnd.random()*(e-w),'tags':{k[0]:k[1],'name':'Ort %d'%i}})
    time.sleep(1.2)
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'elements':els}))
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'interpreter' in u:return ovp(r)
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch();ctx=b.new_context(viewport={'width':1280,'height':850})
    h=ctx.new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1500)
    print('prefetch reqs after 9s:',end=' ');h.wait_for_timeout(9000);print(len(REQ))
    # go to Stockholm-ish center of stop 2 via map
    h.evaluate("document.querySelector('#tl [data-go]')&&0")
    h.evaluate("X('map.setView([59.33,18.06],15,{animate:false})')")
    t0=time.time();h.wait_for_timeout(200)
    for i in range(40):
        n=h.locator('.poi').count()
        if n>20:break
        h.wait_for_timeout(100)
    print('first view: markers',n,'after %.1fs'%(time.time()-t0),'reqs',len(REQ),'status',repr(h.inner_text('#poiSt')))
    h.wait_for_timeout(3000);REQ.clear()
    for z in [14,16,15,14,15]:
        h.evaluate("X('map.setZoom(%d,{animate:false})')"%z);h.wait_for_timeout(250);print(' zoom',z,'markers',h.locator('.poi').count(),'status',repr(h.inner_text('#poiSt')))
    print('reqs during zooming',len(REQ))
    h.screenshot(path=O+'poi_z15.png')
    REQ.clear();h.reload();h.wait_for_timeout(3500)
    h.evaluate("X('map.setView([59.33,18.06],15,{animate:false})')");h.wait_for_timeout(500);print('after reload markers',h.locator('.poi').count(),'reqs',len(REQ))
    REQ.clear();h.evaluate("X('map.panBy([900,0],{animate:false})')");h.wait_for_timeout(2600);print('pan: reqs',len(REQ),'markers',h.locator('.poi').count())
    b.close()
print(errs);srv.shutdown()
