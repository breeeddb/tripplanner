import os,sys
sys.path.insert(0,'.')
# Ausgabe speichern: Animation über das ganze Fenster, danach alles wieder sauber
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8861);B='http://127.0.0.1:8861/';bad=[];O=os.environ.get('OUT','out')+'/'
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
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':760},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs,reduced_motion=rm).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(600);print(w,cs,rm)
        X=lambda c:h.evaluate('c=>X(c)',c);E=lambda:[v for v in S.DB.values() if v.get('t')=='#exp'];auf=lambda:h.locator('#kaDlg.show').count();fx=lambda:h.locator('.kfx').count()
        X("P.crew=['Pauline','Tom','Mia'];save()");h.click('[data-tab=kasse]');h.wait_for_timeout(300)
        h.click('[data-knew]');h.wait_for_timeout(200);h.click('#kaForm .ok');h.wait_for_timeout(150);ok('ohne Betrag keine Animation, Fenster bleibt',fx()==0 and auf()==1 and 'Betrag' in h.inner_text('#kaErr'))
        h.fill('#kaAmt','25');h.click('[data-kper="1"]');h.fill('#kaTi','Museum');h.click('[data-kc=spass]');h.click('#kaForm .ok');h.wait_for_timeout(120)
        ok('sofort gespeichert',len(E())==1 and E()[0]['amt']==100,E())
        if rm=='reduce':ok('reduzierte Bewegung: Fenster gleich zu, Meldung unten',fx()==0 and auf()==0 and h.inner_text('#toast')=='Ausgabe eingetragen')
        else:
            ok('Animation läuft im Fenster',fx()==1 and auf()==1);h.wait_for_timeout(700);t=h.inner_text('.kfx');r=h.evaluate("(()=>{const a=document.querySelector('.kfx').getBoundingClientRect(),b=document.querySelector('#kaDlg .box').getBoundingClientRect();return[Math.abs(a.top-b.top),Math.abs(a.height-b.height),Math.abs(a.width-b.width)]})()");ok('füllt das ganze Feld, zeigt Betrag',max(r)<1.5 and '100,00' in t and 'Ausgabe eingetragen' in t,(r,t));h.wait_for_timeout(330);m=h.evaluate("(()=>{const c=e=>{const r=document.querySelector(e).getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]},o=c('.kfx .di'),d=e=>Math.hypot(o[0]-c(e)[0],o[1]-c(e)[1]);return[d('.kfx .kh path'),d('.kfx .ki'),+getComputedStyle(document.querySelector('.kfx .ki')).opacity]})()");ok('Haken sitzt mittig, Symbol ist weg',m[0]<.6 and m[2]==0,m);h.screenshot(path=O+f'speichern_{w}.png')
            h.wait_for_timeout(1500);ok('danach zu und aufgeräumt',fx()==0 and auf()==0 and h.locator('.kfa').count()==0 and not h.evaluate("document.querySelector('#kaDlg .box').getAttribute('style')") and h.evaluate("document.getElementById('kaDlg').getAnimations({subtree:true}).length")==0)
        h.locator('[data-ked]').first.click();h.wait_for_timeout(300);ok('Fenster geht normal wieder auf',auf()==1 and h.is_visible('#kaAmt') and h.input_value('#kaTi')=='Museum');h.fill('#kaAmt','90');h.click('#kaForm .ok');h.wait_for_timeout(500)
        if rm!='reduce':
            ok('beim Ändern steht „geändert“','Ausgabe geändert' in h.inner_text('.kfx'));h.mouse.click(w/2,300);h.wait_for_timeout(80);ok('Antippen überspringt',fx()==0 and auf()==0)
        ok('Änderung gespeichert, keine Dublette',[e['amt'] for e in E()]==[90],E())
        h.click('[data-knew]');h.wait_for_timeout(150);h.fill('#kaAmt','5');h.keyboard.press('Enter');h.wait_for_timeout(300);X('openKa(null)');h.wait_for_timeout(1900);ok('neu geöffnet während der Animation bleibt offen',auf()==1 and fx()==0 and h.input_value('#kaAmt')=='');h.context.close()
    b.close()
print(bad);srv.shutdown()
