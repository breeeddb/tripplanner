import os,sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8827);B='http://127.0.0.1:8827/';errs=[];O=os.environ.get('OUT','out')+'/'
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
    b=pw.chromium.launch();h=b.new_page(viewport={'width':1280,'height':850},device_scale_factor=2);setup(h)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(800)
    h.evaluate("X(`(()=>{const R=route();const a=R[3];P.stops.push(...cleanTrip({stops:[{id:'sg1',name:'Idee: Lübeck',lat:a.lat+0.25,lng:a.lng+0.6,role:'stay',mode:'train',sug:true,by:'Robin',u:Date.now()},{id:'sg2',name:'Idee: Café',lat:a.lat+0.1,lng:a.lng-0.5,role:'food',mode:'train',sug:true,by:'Robin',u:Date.now()}]}).stops);save();map.setView([a.lat+0.1,a.lng],8,{animate:false})})()`)");h.wait_for_timeout(1200)
    print('sug pins',h.locator('.pin.s').count(),'bulbs',h.locator('.pin.s small svg').count())
    bb=h.locator('.pin.s').first.bounding_box();h.screenshot(path=O+'sug_pin.png',clip={'x':bb['x']-140,'y':bb['y']-90,'width':320,'height':200})
    h.click('#legendBtn') if h.locator('#legendBtn').count() else None
    b.close()
print(errs);srv.shutdown()
