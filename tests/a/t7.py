import os
import sys,json
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8794);B='http://127.0.0.1:8794/';errs=[];calls=[]
MOCK=open('mock.js').read()
ELS=[{'type':'node','id':1,'lat':68.2345,'lon':14.5680,'tags':{'shop':'supermarket','name':'Coop Extra Svolvær'}},{'type':'node','id':2,'lat':68.2335,'lon':14.5640,'tags':{'amenity':'restaurant','name':'Børsen Spiseri'}},{'type':'way','id':3,'center':{'lat':68.2350,'lon':14.5620},'tags':{'tourism':'hotel','name':'Thon Hotel Lofoten'}}]
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        if 'overpass' in u:
            calls.append(u.split('/')[2])
            if 'overpass-api.de' in u:return r.fulfill(status=504,body='busy')
            return r.fulfill(status=200,content_type='application/json',body=json.dumps({'elements':ELS}))
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200)
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Lofoten 2027');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    print('host first tab',h.inner_text('#tabs .on'),'| tabs',h.inner_text('#tabs').replace('\n',' '))
    h.evaluate("()=>{}");
    print('poi status zoomed out',h.inner_text('#poiSt'),h.is_visible('#poiSt'))
    # zoom to Svolvær via keyboard? use search result? set view via leaflet internal: simulate by many zoom clicks
    [ (h.click('.leaflet-control-zoom-in'),h.wait_for_timeout(450)) for i in range(14)]
    h.wait_for_timeout(2500);print('poi status',repr(h.inner_text('#poiSt')),'markers',h.locator('.poi').count(),'calls',calls)
    # symbol legend
    h.click('text=Symbole');h.wait_for_timeout(200);print('legend has Supermarkt','Supermarkt' in h.inner_text('body'))
    url=None
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000);f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(500)
    print('crew first tab',f.inner_text('#tabs .on'))
    f.click('[data-tab="route"]');f.reload();f.wait_for_timeout(2000);print('crew second visit tab',f.inner_text('#tabs .on'))
    b.close()
print(errs);srv.shutdown()
