import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8817);B='http://127.0.0.1:8817/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':850},device_scale_factor=2).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1200)
    # host writes a comment and claims pack item first under old name
    h.click('#setBtn');h.wait_for_timeout(200);print('host field',h.input_value('#tHost'),h.is_visible('#tHostL'))
    h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-17');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.fill('#tHost','Sami');h.click('#tOk');h.wait_for_timeout(800)
    print('trip host',[v.get('host') for k,v in DB.items() if k.count('/')==1],'me',h.evaluate("X('me')"),'people',h.evaluate("X('people()')"))
    # conflict
    h.click('#setBtn');h.fill('#tHost','Jonas');h.click('#tOk');h.wait_for_timeout(300);print('conflict err',h.inner_text('#tErr'));h.click('#tNo')
    # new trip default name
    h.click('#allTrips');h.wait_for_timeout(300);h.click('#newTrip');print('new trip default',h.input_value('#tHost'));h.fill('#tName','Skitrip');h.fill('#tStart','2027-02-10');h.fill('#tEnd','2027-02-14');h.fill('#tHost','Schmüli');h.click('#tOk');h.wait_for_timeout(800)
    print('trips',sorted((v.get('title'),v.get('host')) for k,v in DB.items() if k.count('/')==1))
    # arrows: make a back-and-forth route: add stop with same coords as earlier stop? use eval: set route last stop to first stop coords
    h.click('#allTrips');h.wait_for_timeout(300);h.locator('.trip',has_text='Lofoten').click();h.wait_for_timeout(1000)
    print('me now',h.evaluate("X('me')"))
    h.evaluate("X(\"(()=>{const R=route();const a=R[0];R[0].mode='train';R[1].mode='train';P.stops.push(cleanTrip({stops:[{id:'back1',name:'Zurück',lat:a.lat,lng:a.lng,role:'stop',mode:'train',order:(R[1].order+R[2].order)/2,by:me,u:Date.now()}]}).stops[0]);save()})()\")")
    h.wait_for_timeout(1500);h.evaluate("X('(()=>{const R=route();map.fitBounds([[R[0].lat,R[0].lng],[R[1].lat,R[1].lng]],{padding:[60,60]})})()')");h.wait_for_timeout(800);h.check('#tDir');h.wait_for_timeout(800)
    print('arrows',h.locator('.dira').count(),'both',h.locator('.dira.both').count())
    bx=h.locator('.dira.both').first.bounding_box();h.screenshot(path=O+'both_arrows.png',clip={'x':bx['x']-200,'y':bx['y']-150,'width':420,'height':320})
    b.close()
print(errs);srv.shutdown()
