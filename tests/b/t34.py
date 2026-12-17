import os,sys,json
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8822);B='http://127.0.0.1:8822/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def cc(lat,lng):
    if lat>58 and lng<16 and lng>4.5 and (lng<12 or lat>65): return 'NO'
    if lat>55.3 and lng>12.7: return 'SE'
    if lat>54.6 and lng<12.7: return 'DK'
    return 'DE'
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'photon.komoot.io/reverse' in u:
            from urllib.parse import urlparse,parse_qs
            q=parse_qs(urlparse(u).query);c=cc(float(q['lat'][0]),float(q['lon'][0]))
            return r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':[{'properties':{'countrycode':c}}]}))
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vw in [(1280,900),(390,844)]:
        h=b.new_context(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=2).new_page();setup(h)
        h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
        if h.locator('[data-upload]').count():h.click('[data-upload]');h.wait_for_timeout(800)
        if vw[0]==1280:
            # zweite, vergangene Reise
            h.click('#newTrip');h.fill('#tName','Ostsee 2025');h.fill('#tStart','2025-07-01');h.fill('#tEnd','2025-07-05');h.click('#tOk');h.wait_for_timeout(800)
            h.evaluate("X(`(()=>{P.stops.push(...cleanTrip({stops:[{id:'o1',name:'Kiel Hbf',lat:54.315,lng:10.132,role:'start',mode:'train',order:1,by:me,u:1},{id:'o2',name:'København H',lat:55.672,lng:12.564,role:'goal',mode:'train',order:2,by:me,u:1}]}).stops);save()})()`)")
            h.wait_for_timeout(500);h.click('#allTrips')
            h.evaluate("X(`(()=>{const t=T.trips.find(x=>x.title.includes('Lofoten'));t.start='2027-08-14';t.end='2027-08-28';syncTrip(t);render()})()`)")
        h.wait_for_timeout(9000)
        print(vw,'kpis',[x.inner_text().replace('\n',' ') for x in h.locator('.st').all()])
        print(' patches',[x.inner_text().replace('\n',' ') for x in h.locator('.patch').all()],'plan',h.locator('.patch.plan').count())
        print(' years',h.locator('#stats [data-syear]').all_inner_texts())
        h.locator('#stats').screenshot(path=O+'stats_%d.png'%vw[0])
        if h.locator('[data-syear="2025"]').count():
            h.click('[data-syear="2025"]');h.wait_for_timeout(300);print(' 2025 kpis',[x.inner_text().replace('\n',' ') for x in h.locator('.st').all()],[x.inner_text().replace('\n',' ') for x in h.locator('.patch').all()])
            h.locator('#stats').screenshot(path=O+'stats_2025_%d.png'%vw[0])
        print(' cc in db',sorted(set(v.get('cc') or '-' for k,v in DB.items() if '/stops/' in k)))
        h.context.close()
    b.close()
print(errs);srv.shutdown()
