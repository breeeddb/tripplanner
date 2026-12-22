import sys;sys.path.insert(0,'.')
# Sicherheit: Code in Namen (Crew-Vorschlag, OpenStreetMap-Ort) darf auf der Karte nie ausgeführt werden
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8846);MOCK=open('mock.js').read()
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'interpreter' in u or 'overpass' in u:return r.fulfill(status=200,json={'elements':[{'type':'node','id':1,'lat':57.432,'lon':15.252,'tags':{'name':'<img src=x onerror=window.__xss=1>','amenity':'restaurant'}}]},headers={'access-control-allow-origin':'*'})
    return r.abort()
bad=[]
def host(b,mob=False):
    c=b.new_context(viewport={'width':390,'height':844} if mob else {'width':1366,'height':900},is_mobile=mob,has_touch=mob);c.route('**/*',rt);p=c.new_page();p.on('dialog',lambda d:d.dismiss());p.goto('http://127.0.0.1:8846/host.html');p.wait_for_timeout(900);p.fill('#liMail','schmuel@example.com');p.fill('#liPw','geheim');p.click('#liOk');p.wait_for_timeout(1300);return p
with sync_playwright() as pw:
    b=pw.chromium.launch();h=host(b);h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None;h.wait_for_timeout(800)
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    c=b.new_context(viewport={'width':1366,'height':900});c.route('**/*',rt);f=c.new_page();f.goto('http://127.0.0.1:8846/index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1500);f.evaluate("()=>X(\"setMe('Robin')\")");f.evaluate("()=>document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))")
    f.evaluate("()=>X(\"openForm({kind:'new',lat:56.5,lng:10})\")");f.wait_for_timeout(300);f.fill('#fName','<img src=x onerror=window.__xss=1>');f.click('#fOk');f.wait_for_timeout(700);print('Vorschlag gespeichert:',[v['name'] for k,v in S.DB.items() if '/stops/' in k and v.get('sug')])
    for mob in (False,True):
        h=host(b,mob);h.locator('.trip').first.click();h.wait_for_timeout(1200);tips=set()
        for near in (False,True):
            if near:h.evaluate("()=>X(\"map.setView([57.432,15.252],17)\")");h.wait_for_timeout(3000)
            mk=h.locator('.leaflet-marker-icon')
            for i in range(mk.count()):
                try:mk.nth(i).tap(timeout=1500,force=True) if mob else mk.nth(i).hover(timeout=1500,force=True)
                except Exception:pass
                h.wait_for_timeout(120);tips|=set(h.locator('.leaflet-tooltip').all_inner_texts())
        x=h.evaluate('()=>!!window.__xss');print('Handy' if mob else 'PC','Code ausgeführt:',x,'| als Text gezeigt:',sorted(t for t in tips if '<img' in t))
        if x:bad.append(mob)
        if not mob and not any('<img' in t for t in tips):bad.append('kein Hinweis')
    b.close()
print(bad);srv.shutdown()
