import os
import sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8821);B='http://127.0.0.1:8821/';errs=[]
MOCK=open('mock.js').read();ANS=[False]
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.on('dialog',lambda d:(print('frage:',d.message.replace('\n',' | ')),d.accept() if ANS[0] else d.dismiss()))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch();h=b.new_page(viewport={'width':1280,'height':850});setup(h)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1000)
    n0=h.evaluate("X('route().length')")
    h.evaluate("X(`(()=>{const R=route();R[R.length-1].u=1;P.stops.splice(P.stops.indexOf(R[R.length-1]),1);save()})()`)");h.wait_for_timeout(500)
    n1=h.evaluate("X('route().length')");print('vorher',n0,'nach Löschen',n1,'Knopf sichtbar',h.is_visible('#undoBtn'))
    ib=h.evaluate("(()=>{const b=document.getElementById('undoBtn').getBoundingClientRect(),i=document.querySelector('#undoBtn .uic').getBoundingClientRect();return Math.round((i.top+i.height/2)-(b.top+b.height/2))})()");print('Pfeil mittig (Abweichung px):',ib)
    h.click('#undoBtn');h.wait_for_timeout(300);print('Fenster:',h.inner_text('#undoDlg .box').replace('\n',' | '))
    h.locator('#undoDlg .box').screenshot(path=os.environ.get('OUT','out')+'/undo_fenster.png');h.locator('#undoBtn').screenshot(path=os.environ.get('OUT','out')+'/undo_knopf.png')
    h.click('#unNo');h.wait_for_timeout(300);print('abgebrochen ->',h.evaluate("X('route().length')"))
    h.click('#undoBtn');h.wait_for_timeout(300);h.click('#unOk');h.wait_for_timeout(400);print('bestätigt ->',h.evaluate("X('route().length')"))
    b.close()
print(errs);srv.shutdown()
