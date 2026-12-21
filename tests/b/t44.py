import os,sys
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8844);B='http://127.0.0.1:8844/';errs=[];O=os.environ.get('OUT','out')+'/'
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
    b=pw.chromium.launch()
    for vw,mob in [((1366,800),False),((390,844),True)]:
        h=b.new_context(viewport={'width':vw[0],'height':vw[1]},is_mobile=mob,has_touch=mob,device_scale_factor=2).new_page();setup(h)
        X=lambda c:h.evaluate('c=>X(c)',c)
        h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
        (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(900)
        h.evaluate("scrollTo(0,0)")
        # Hin- und Rückfahrt gleiche Strecke: letzten Halt = erster Halt
        X("(()=>{const R=tStops(P),a=R[0];P.stops.push({...a,id:'back',order:R[R.length-1].order+1,role:'goal',via:[],u:Date.now()});save()})()");h.wait_for_timeout(300)
        h.click('#blindBtn');h.wait_for_timeout(300)
        n=h.locator('#vlList [data-vl]').count();print(vw,'Fahrten im Fenster:',n,'| erste:',h.locator('#vlList [data-vl]').first.inner_text().replace('\n',' '))
        if not mob:h.locator('#vlDlg .box').screenshot(path=O+'blind_liste.png')
        h.locator('#vlList [data-vl]').nth(1).click();h.wait_for_timeout(700)
        print(' Hinweis:',h.inner_text('#hint')[:70],'| Knopf:',h.inner_text('#blindBtn'))
        sid=X("viaFor");X("(()=>{const s=byId(viaFor),R=route(),nx=R[R.indexOf(s)+1];const ll=map.latLngToContainerPoint([(s.lat+nx.lat)/2,(s.lng+nx.lng)/2]);window.__p=[ll.x,ll.y]})()")
        p=h.evaluate("window.__p");mb=h.locator('#map').bounding_box();print(' Klick bei',p,mb,h.evaluate('([x,y])=>{const e=document.elementFromPoint(x,y);return e.tagName+"."+(e.className.baseVal||e.className)}',[mb['x']+p[0],mb['y']+p[1]]),h.evaluate('scrollY'));h.mouse.click(mb['x']+p[0],mb['y']+p[1]);h.wait_for_timeout(500)
        print(' Blindpunkte an Fahrt:',X("byId('"+sid+"').via.length"),'| Marker:',h.locator('.via2').first.inner_text() if h.locator('.via2').count() else None)
        h.click('#blindBtn');h.wait_for_timeout(300);print(' nach Fertig aktiv:',X("viaFor"))
        h.locator('.via2').first.click(force=True);h.wait_for_timeout(300)
        print(' Fenster:',h.is_visible('#vpDlg'),h.inner_text('#vpLeg').replace('\n',' '))
        h.locator('#vpDlg .box').screenshot(path=O+('blind_punkt_handy.png' if mob else 'blind_punkt.png'))
        h.click('#vpDel');h.wait_for_timeout(300);print(' entfernt:',X("byId('"+sid+"').via.length"))
        h.context.close()
    b.close()
print(errs);srv.shutdown()
