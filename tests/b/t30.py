import os
import sys,json,math,re
sys.path.insert(0,'.')
from srv import start
from urllib.parse import unquote_plus,urlparse,parse_qs
from playwright.sync_api import sync_playwright
srv=start(8818);B='http://127.0.0.1:8818/';errs=[];CALLS=[]
MOCK=open('mock.js').read()
def km(a,b):
    R=6371;t=math.pi/180;dl=(b[0]-a[0])*t;dg=(b[1]-a[1])*t;x=math.sin(dl/2)**2+math.cos(a[0]*t)*math.cos(b[0]*t)*math.sin(dg/2)**2;return 2*R*math.asin(math.sqrt(x))
MAR=(54.776,11.50)
def br(r):
    q=parse_qs(urlparse(r.request.url).query)['lonlats'][0].replace('%7C','|').split('|')
    a=tuple(map(float,q[0].split(',')))[::-1];b=tuple(map(float,q[1].split(',')))[::-1];d=km(a,b);CALLS.append((a,b,round(d)))
    if d>250:return r.fulfill(status=500,body='err')
    k=d*1.25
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
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_page();setup(h)
    # seed an old bad cache entry and a good one
    h.goto(B+'index.html');h.evaluate("""localStorage.setItem('nordwaerts-routes',JSON.stringify({'train|53.5510,9.9930|55.6720,12.5640':{p:[[53.55,9.99],[55.67,12.56]],km:714,ok:1},'train|59.3300,18.0600|68.4400,17.4300':{p:[[1,1],[2,2]],km:1459,ok:1}}))""")
    h.reload();h.wait_for_timeout(1500)
    print('cache after purge',h.evaluate("Object.keys(X('RC'))"))
    r=h.evaluate("X(\"brSeg({lat:53.551,lng:9.993},{lat:55.672,lng:12.564},'rail',0)\").then(r=>({km:Math.round(r.km),pts:r.pts}))")
    print('result',r)
    b.close()
print(errs);srv.shutdown()
