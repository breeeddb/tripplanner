import os,sys
sys.path.insert(0,'.')
# Packliste: Animation beim Hinzufügen und beim Abhaken
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8863);B='http://127.0.0.1:8863/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,cs,rm in[(390,'light','no-preference'),(360,'dark','no-preference'),(1200,'light','no-preference'),(390,'light','reduce')]:
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':780},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs,reduced_motion=rm).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(600);print(w,cs,rm)
        X=lambda c:h.evaluate('c=>X(c)',c);fx=lambda:h.locator('.kfx').count();neu=lambda t,c:(h.fill('#pText',t),h.select_option('#pCat',c),h.wait_for_timeout(500));wild=rm!='reduce'
        h.click('[data-tab=pack]');h.wait_for_timeout(4000);neu('Regenjacke','Kleidung');h.click('#pQty [data-q="1"]');h.click('#pAddBtn');h.wait_for_timeout(100)
        ok('sofort eingetragen',X('P.pack.map(k=>k.text+k.qty)')==['Regenjacke2'])
        if wild:
            ok('Animation läuft',fx()==1);h.wait_for_timeout(750);t=h.inner_text('.kfx');r=h.locator('.kfx .am').bounding_box();ok('Name, Anzahl und Text sichtbar','2× Regenjacke' in t and 'Eingetragen' in t and r['y']>0 and r['y']+r['height']<780,(t,r));h.screenshot(path=O+f'pack_neu_{w}.png')
            h.wait_for_timeout(1700);q=h.locator('#pAdd').bounding_box();ok('danach aufgeräumt, Eingabe wieder klein',fx()==0 and q['height']<70 and h.locator('.kfw').count()==0 and not h.evaluate("document.querySelector('#pAdd').getAttribute('style')"),q)
        else:ok('reduzierte Bewegung: nur Meldung',fx()==0 and h.inner_text('#toast')=='Eingetragen')
        neu('Zelt','Ausrüstung');h.click('#pAddBtn');h.wait_for_timeout(200);h.fill('#pText','Seil');h.wait_for_timeout(100);ok('Weiterschreiben überspringt',fx()==0 and h.input_value('#pText')=='Seil');h.click('#pAddBtn');h.wait_for_timeout(100)
        if wild:h.click('#pAdd',position={'x':60,'y':20});h.wait_for_timeout(100);ok('Antippen überspringt',fx()==0)
        ok('alle drei drin',len(X('P.pack'))==3);h.wait_for_timeout(1200)
        # Abhaken
        X("pFilter='all';PCATS.forEach(c=>POPEN.add(c));renderPack()");Z=lambda t:h.locator('#pList li',has_text=t);Z('Zelt').scroll_into_view_if_needed();Z('Zelt').locator('[data-chk]').click();h.wait_for_timeout(300);h.click('#ckOk');h.wait_for_timeout(60)
        ok('abgehakt und gezählt',Z('Zelt').locator('[data-chk]').is_checked() and h.inner_text('#pDone')=='1')
        if wild:
            ok('kurze Animation an der Zeile',h.locator('li.pkd').count()==1);h.evaluate("document.getAnimations().forEach(a=>a.pause())")
            for i,t in enumerate((40,160,280,420,600)):
                h.evaluate("t=>document.getAnimations().forEach(a=>{if(/^pk/.test(a.animationName||''))a.currentTime=t})",t);r=Z('Zelt').bounding_box();h.screenshot(path=O+f'pack_haken_{w}_{i}.png',clip={'x':0,'y':max(0,r['y']-8),'width':min(w,430),'height':r['height']+16})
            h.evaluate("document.getAnimations().forEach(a=>a.play())")
        h.wait_for_timeout(1300);ok('danach wieder ruhig',h.locator('.pkd,.pkf').count()==0 and 'done' in Z('Zelt').get_attribute('class'))
        if wild:
            m=h.evaluate("()=>{const g=[...document.querySelectorAll('.pgrp')].find(e=>e.innerText.includes('Zelt'));g.querySelector('.pcat').click();document.body.offsetWidth;const b=g.querySelector('.pbody');b.getAnimations().forEach(a=>{a.pause();a.currentTime=60});const x=b.getBoundingClientRect(),y=b.firstElementChild.getBoundingClientRect();return[x.height,y.height]}");ok('Zuklappen: keine leere Fläche unter dem Inhalt',10<m[0]<=m[1]+1,m);h.evaluate("document.getAnimations().forEach(a=>a.play())");h.wait_for_timeout(500);X("PCATS.forEach(c=>POPEN.add(c));renderPack()")
        X("pFilter='open';renderPack()");Z('Seil').locator('[data-chk]').click();h.wait_for_timeout(300);h.click('#ckOk');h.wait_for_timeout(200)
        if wild:ok('Noch offen: Zeile bleibt kurz stehen',Z('Seil').count()==1 and h.inner_text('#pDone')=='2')
        h.wait_for_timeout(1300);ok('dann ist sie weg',Z('Seil').count()==0 and h.inner_text('#pDone')=='2' and Z('Regenjacke').count()==1)
        X("pFilter='all';renderPack()");Z('Zelt').locator('[data-chk]').click();h.wait_for_timeout(200);ok('Haken entfernen ohne Animation',h.locator('.pkd').count()==0 and h.inner_text('#pDone')=='1');ok('nichts läuft aus dem Bild',h.evaluate('document.documentElement.scrollWidth<=innerWidth'));h.context.close()
    b.close()
print(bad);srv.shutdown()
