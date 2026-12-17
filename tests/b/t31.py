import os
import sys,json,math,re
sys.path.insert(0,'.')
from srv import start,DB
from urllib.parse import unquote_plus,urlparse,parse_qs
from playwright.sync_api import sync_playwright
srv=start(8819);B='http://127.0.0.1:8819/';errs=[];CALLS=[];FAILNEXT=[0]
MOCK=open('mock.js').read()
def km(a,b):
    R=6371;t=math.pi/180;dl=(b[0]-a[0])*t;dg=(b[1]-a[1])*t;x=math.sin(dl/2)**2+math.cos(a[0]*t)*math.cos(b[0]*t)*math.sin(dg/2)**2;return 2*R*math.asin(math.sqrt(x))
MAR=(54.776,11.50)
def br(r):
    q=parse_qs(urlparse(r.request.url).query)['lonlats'][0].replace('%7C','|').split('|')
    a=tuple(map(float,q[0].split(',')))[::-1];b=tuple(map(float,q[1].split(',')))[::-1];d=km(a,b);CALLS.append((a,b,round(d)))
    if d>250:return r.fulfill(status=500,body='err')
    if FAILNEXT[0]>0:
        FAILNEXT[0]-=1;return r.fulfill(status=503,body='busy')
    k=d*1.25
    ODE=(55.401,10.387);ROS=(54.078,12.131)
    if km(a,ODE)<5 or km(b,ODE)<5:return r.fulfill(status=503,body='busy')
    if km(a,ROS)<5 and b[1]>12.4:k=d*4
    PUT=(54.50,11.24)
    if km(a,PUT)<5 and b[1]>12:k=d*3.5
    if km(a,MAR)<5 or km(b,MAR)<5:k=d*2.6 if km(a,MAR)<5 and b[1]<11 or km(b,MAR)<5 and a[1]<11 else d*1.3
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'geometry':{'coordinates':[[a[1],a[0]],[b[1],b[0]]]},'properties':{'track-length':str(k*1000)}}]}))
ST=[(54.776,11.50,'Maribo'),(55.401,10.387,'Odense'),(54.078,12.131,'Rostock'),(54.50,11.24,'Puttgarden')]
def ovp(r):
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'elements':[{'type':'node','id':i,'lat':a,'lon':b,'tags':{'railway':'station','name':n}} for i,(a,b,n) in enumerate(ST)]}))
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'brouter.de' in u:return br(r)
        if 'interpreter' in u:return ovp(r)
        if 'router.project-osrm' in u or 'osrm' in u:return r.abort()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':850}).new_page();setup(h);h.on('dialog',lambda d:d.accept())
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1000)
    # build a tiny route: Hamburg -> Kopenhagen (train), Kopenhagen -> Malmö
    h.evaluate("""X(`(()=>{P.stops=[];const mk=(id,n,la,lo,o)=>cleanTrip({stops:[{id,name:n,lat:la,lng:lo,role:'transfer',mode:'train',order:o,by:me,u:Date.now()}]}).stops[0];P.stops.push(mk('s1','Hamburg Hbf',53.551,9.993,1),mk('s2','København H',55.672,12.564,2),mk('s3','Malmö C',55.609,13.000,3));save()})()`)""")
    FAILNEXT[0]=1
    h.wait_for_timeout(30000)
    print('calls',[c[2] for c in CALLS])
    print('leg text',[x.inner_text().split('\n')[0][:140] for x in h.locator('#tl .legi').all()])
    import json as J
    g={k.split('/')[-1]:(v.get('geo') or {}).get('km') for k,v in DB.items() if '/stops/' in k};print('geo in db',g)
    print('detour buttons',h.locator('[data-rok]').count())
    if h.locator('[data-rok]').count():
        h.locator('[data-rok]').first.click();h.wait_for_timeout(1500);print('after ok geo',{k.split('/')[-1]:(v.get('geo') or {}).get('ok') for k,v in DB.items() if '/stops/' in k})
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    n0=len(CALLS)
    c=b.new_context(viewport={'width':390,'height':800}).new_page();setup(c);c.goto(url);c.wait_for_timeout(3000)
    if c.is_visible('#nameDlg'):
        c.locator('#nNames button').first.click() if c.locator('#nNames button').count() else (c.fill('#nIn','Jo'),c.click('#nameForm .ok'))
        c.wait_for_timeout(300)
        if c.is_visible('#avNo'):c.click('#avNo')
    c.click('[data-tab="route"]');c.wait_for_timeout(1500)
    print('crew brouter calls',len(CALLS)-n0,'crew legs',[x.inner_text().split('\n')[0][:120] for x in c.locator('#tl .legi').all()])
    # recalc button
    h.locator('[data-rre]').first.click();h.wait_for_timeout(9000);print('after recalc calls',len(CALLS)-n0,[x.inner_text().split('\n')[0][:100] for x in h.locator('#tl .legi').all()])
    b.close()
print(errs);srv.shutdown()
