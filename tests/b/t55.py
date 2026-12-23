import os,sys
sys.path.insert(0,'.')
# „Bezahlt“ gedrückt halten, zurücklaufen beim Loslassen, Rückfrage im Stil der Seite
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8856);B='http://127.0.0.1:8856/';bad=[];O=os.environ.get('OUT','out')+'/'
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
FILL="(()=>{const m=getComputedStyle(document.querySelector('.hb .f')).clipPath.match(/inset\\(\\S+ ([\\d.]+)/);return m?100-+m[1]:100})()"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,hh,mob,cs in [(390,844,True,'light'),(360,740,True,'dark'),(1366,900,False,'dark')]:
        for k in list(S.DB):S.DB.pop(k)
        h=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:200]));h.on('dialog',lambda d:(bad.append('Browser-Meldung: '+d.message),d.accept()));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(600);print(w,cs)
        X=lambda c:h.evaluate('c=>X(c)',c);pays=lambda:sum(v.get('k')=='pay' for v in S.DB.values())
        X("P.crew=['Pauline','Tom'];P.av={Pauline:'fox|#e65100',Tom:'bear|#6a4fb3'};P.comments=[cleanExp({id:'e1',k:'exp',who:me,ti:'Einkauf',amt:9.24,cur:'EUR',payer:me,fw:[me,'Pauline','Tom'],day:'2026-12-23',at:1,byUid:UID()}),cleanExp({id:'e2',k:'exp',who:me,ti:'Bus',amt:4,cur:'EUR',payer:'Tom',fw:[me,'Tom'],day:'2026-12-23',at:2,byUid:UID()})];save()");h.click('[data-tab=kasse]');h.wait_for_timeout(500)
        h.locator('.hb').first.scroll_into_view_if_needed();q=h.locator('.hb').first.bounding_box();h.mouse.move(q['x']+q['width']/2,q['y']+q['height']/2)
        # halb halten, loslassen: läuft zurück
        h.mouse.down();h.wait_for_timeout(600);v1=h.evaluate(FILL);h.screenshot(path=O+f'halten_{w}.png');h.mouse.up();h.wait_for_timeout(120);v2=h.evaluate(FILL);h.wait_for_timeout(600);v3=h.evaluate(FILL)
        ok('füllt sich, läuft nach dem Loslassen weich zurück',20<v1<90 and 0<v2<v1 and v3==0,(round(v1),round(v2),v3));ok('nichts gespeichert, kein Fenster',pays()==0 and not h.is_visible('#cfDlg'))
        # rausziehen bricht ab
        h.mouse.down();h.wait_for_timeout(300);h.mouse.move(q['x']-80,q['y']-60);h.wait_for_timeout(1300);ok('Finger wegziehen bricht ab',pays()==0 and h.locator('.hb.on').count()==0);h.mouse.up()
        # Änderung von außen während des Haltens stört nicht
        h.mouse.move(q['x']+q['width']/2,q['y']+q['height']/2);n0=h.locator('.kst .hb').count();h.mouse.down();h.wait_for_timeout(300);X("render()");h.wait_for_timeout(300);ok('Neuzeichnen unterbricht das Halten nicht',h.locator('.hb.on').count()==1);h.wait_for_timeout(700);h.screenshot(path=O+f'fertig_{w}.png');ok('ganz gehalten: Haken',h.locator('.hb.done').count()==1);h.mouse.up();h.wait_for_timeout(1100)
        ok('genau eine Zahlung, Zeile weg, kein Fenster',pays()==1 and h.locator('.kst .hb').count()==n0-1 and not h.is_visible('#cfDlg'),(pays(),n0))
        # kurz antippen: Rückfrage
        (h.locator('.hb').first.tap if mob else h.locator('.hb').first.click)();h.wait_for_timeout(500);t=h.inner_text('#cfDlg').replace('\n',' ');ok('kurzes Antippen fragt nach','gezahlt?' in t and 'Ja, bezahlt' in t,t);h.screenshot(path=O+f'frage_{w}.png');r=h.locator('#cfDlg .box').bounding_box();ok('Fenster passt ins Bild',r['x']>=0 and r['x']+r['width']<=w and h.evaluate("document.querySelector('#cfDlg .box').scrollWidth<=document.querySelector('#cfDlg .box').clientWidth"))
        h.keyboard.press('Escape');h.wait_for_timeout(200);ok('Escape: nichts passiert',pays()==1 and not h.is_visible('#cfDlg'))
        h.locator('.hb').first.click();h.wait_for_timeout(200);h.click('#cfOk');h.wait_for_timeout(500);ok('Bestätigen speichert',pays()==2 and 'ausgeglichen' in h.inner_text('#vKasse'))
        # Zahlung wieder löschen, Ausgabe löschen – ebenfalls ohne Browser-Meldung
        h.locator('[data-ked]').first.click();h.wait_for_timeout(300);h.screenshot(path=O+f'loeschen_{w}.png');h.click('#cfOk');h.wait_for_timeout(400);ok('Zahlung löschen',pays()==1)
        h.locator('.hb').first.focus();h.keyboard.down('Enter');h.wait_for_timeout(1400);h.keyboard.up('Enter');h.wait_for_timeout(1000);ok('Tastatur: Enter halten geht auch',pays()==2)
        h.locator('[data-ked]',has_text='Einkauf').click();h.wait_for_timeout(200);h.click('#kaDel');h.wait_for_timeout(300);ok('Löschfrage liegt über dem Fenster','Ausgabe löschen?' in h.inner_text('#cfT'));h.click('#cfDlg .no');h.wait_for_timeout(150);ok('Abbrechen behält sie',h.is_visible('#kaDlg') and 'trips/lofoten/comments/e1' in S.DB);h.click('#kaDel');h.wait_for_timeout(200);h.click('#cfOk');h.wait_for_timeout(500);ok('Ausgabe gelöscht','trips/lofoten/comments/e1' not in S.DB and not h.is_visible('#kaDlg'))
        h.context.close()
    b.close()
print(bad);srv.shutdown()
