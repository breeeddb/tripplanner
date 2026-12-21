import sys;sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8845);MOCK=open('mock.js').read();errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_context(viewport={'width':1366,'height':800}).new_page();h.on('pageerror',lambda e:errs.append(str(e)))
    h.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127') else (r.fulfill(status=200,content_type='text/javascript',body=MOCK) if 'firebase-app-compat' in r.request.url else r.fulfill(status=200,content_type='text/javascript',body='') if 'gstatic' in r.request.url else r.abort()))
    h.goto('http://127.0.0.1:8845/host.html');h.wait_for_timeout(900);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1200)
    (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(500)
    X=lambda c:h.evaluate('c=>X(c)',c)
    X("""(()=>{const line=(rw,pts)=>({type:'way',tags:{railway:rw},geometry:pts.map(([la,lo])=>({lat:la,lon:lo}))});
      const U=[line('subway',[[48.100,11.500],[48.120,11.530],[48.140,11.560]]),line('subway',[[48.140,11.560],[48.170,11.580],[48.200,11.600]]),{type:'way',tags:{railway:'platform'},geometry:[{lat:48.1,lon:11.5},{lat:48.1001,lon:11.5001}]}];
      const T=[line('tram',[[48.100,11.500],[48.110,11.540],[48.130,11.600],[48.150,11.640]])];
      window.__ov=[];overpass=async q=>{__ov.push(q.includes('subway')?'U':'T');if(window.__mode==='U')return q.includes('subway')?U:[];if(window.__mode==='T')return q.includes('subway')?[]:T;return[]}})()""")
    for mode,a,bb in [('U',(48.101,11.502),(48.199,11.598)),('T',(48.101,11.501),(48.149,11.638)),('none',(48.1,11.5),(48.2,11.6))]:
        h.evaluate(f"window.__mode='{mode}';window.__ov=[]")
        r=X(f"localRoute([{{lat:{a[0]},lng:{a[1]}}},{{lat:{bb[0]},lng:{bb[1]}}}]).then(r=>JSON.stringify([r.lt,r.pts.length,Math.round(r.km*10)/10])).catch(e=>'Fehler: '+e.message)")
        print(mode,'->',r,'Abfragen:',h.evaluate("window.__ov"))
    h.evaluate("window.__mode='T'");h.locator('.trip').first.click();h.wait_for_timeout(800)
    X("(()=>{const R=route();R[0].lat=48.101;R[0].lng=11.501;R[1].lat=48.149;R[1].lng=11.638;R[0].mode='local';R[0].via=[];save()})()");h.wait_for_timeout(1000);[h.wait_for_timeout(1000) for _ in range(25) if 'berechnet' in X("(()=>{const R=route();return leg(R[0],R[1],'local',true).note})()")]
    print('Notiz:',X("(()=>{const R=route();return leg(R[0],R[1],'local').note})()"))
    b.close()
print(errs);srv.shutdown()
