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
        L=h.locator('[data-kpaid]');L.first.scroll_into_view_if_needed();n0=L.count()
        (L.first.tap if mob else L.first.click)();h.wait_for_timeout(500);x=h.inner_text('#cfDlg').replace('\n',' ');ok('Antippen fragt nach','gezahlt?' in x and 'Ja, bezahlt' in x and 'gedrückt halten' in x,x);h.screenshot(path=O+f'frage_{w}.png');r=h.locator('#cfDlg .box').bounding_box();ok('Fenster passt ins Bild',r['x']>=0 and r['x']+r['width']<=w and h.evaluate("document.querySelector('#cfDlg .box').scrollWidth<=document.querySelector('#cfDlg .box').clientWidth"))
        q=h.locator('#cfOk').bounding_box();mx,my=q['x']+q['width']/2,q['y']+q['height']/2;h.mouse.move(mx,my)
        h.mouse.down();h.wait_for_timeout(60);h.mouse.up();h.wait_for_timeout(700);ok('nur kurz getippt: nichts passiert, Fenster bleibt',pays()==0 and h.is_visible('#cfDlg'))
        h.mouse.down();h.wait_for_timeout(650);v1=h.evaluate(FILL);h.screenshot(path=O+f'halten_{w}.png');h.mouse.up();h.wait_for_timeout(120);v2=h.evaluate(FILL);h.wait_for_timeout(700);v3=h.evaluate(FILL)
        ok('füllt sich, läuft nach dem Loslassen weich zurück',20<v1<92 and 0<v2<v1 and v3==0,(round(v1),round(v2),v3));ok('nichts gespeichert, kein neues Fenster, Frage steht noch',pays()==0 and h.locator('.dlg.show').count()==1 and h.is_visible('#cfDlg'))
        h.mouse.down();h.wait_for_timeout(300);h.mouse.move(mx,my-160);h.wait_for_timeout(1300);ok('Finger wegziehen bricht ab',pays()==0 and h.locator('.hb.on').count()==0);h.mouse.up();h.wait_for_timeout(200)
        if h.locator('#cfDlg.show').count()==0:bad.append('Fenster ist beim Wegziehen zugegangen')
        h.mouse.move(mx,my);h.mouse.down();h.wait_for_timeout(300);X("render()");h.wait_for_timeout(1000);h.screenshot(path=O+f'fertig_{w}.png');ok('ganz gehalten: Haken und „Bezahlt“',h.locator('.hb.done').count()==1 and h.inner_text('.hb .dn').strip()=='Bezahlt');h.mouse.up();h.wait_for_timeout(1900)
        ok('genau eine Zahlung, Zeile weg, Fenster zu',pays()==1 and L.count()==n0-1 and h.locator('.dlg.show').count()==0,(pays(),n0,L.count()))
        L.first.click();h.wait_for_timeout(300);h.keyboard.press('Escape');h.wait_for_timeout(200);ok('Escape: nichts passiert',pays()==1 and h.locator('#cfDlg.show').count()==0)
        # Betrag ändert sich, während die Frage offen ist
        L.first.click();h.wait_for_timeout(300);X("P.comments.push(cleanExp({id:'e3',k:'exp',who:me,ti:'Eis',amt:2,cur:'EUR',payer:me,fw:P.crew,day:'2026-12-23',at:3,byUid:UID()}));save()");h.click('#cfOk',delay=1200);ok('kein Haken, wenn nichts verbucht wird',h.locator('.hb.done').count()==0 and h.locator('#cfDlg.show').count()==0);h.wait_for_timeout(700);ok('veralteter Betrag wird nicht verbucht',pays()==1 and 'geändert' in h.inner_text('#toast'),h.inner_text('#toast'));X("P.comments=P.comments.filter(c=>c.id!=='e3');save()");h.wait_for_timeout(300)
        L.first.focus();h.keyboard.press('Enter');h.wait_for_timeout(300);h.keyboard.down('Enter');h.wait_for_timeout(1400);h.keyboard.up('Enter');h.wait_for_timeout(1900);ok('Tastatur: Enter halten',pays()==2 and 'ausgeglichen' in h.inner_text('#vKasse'),pays())
        h.locator('[data-ked]').first.click();h.wait_for_timeout(300);h.screenshot(path=O+f'loeschen_{w}.png');ok('Löschen: Hinweis zum Halten, roter Knopf',h.locator('#cfOk.hb.bad').count()==1 and h.is_visible('#cfH'));q=h.locator('#cfOk').bounding_box();h.mouse.move(q['x']+q['width']/2,q['y']+q['height']/2);h.mouse.down();h.wait_for_timeout(650);h.screenshot(path=O+f'loeschen_halten_{w}.png');h.mouse.up();h.wait_for_timeout(700);ok('zu früh losgelassen: nichts gelöscht, Frage bleibt',pays()==2 and h.is_visible('#cfDlg'));h.click('#cfOk',delay=1400);h.wait_for_timeout(1900);ok('Fenster zu',h.locator('.dlg.show').count()==0);ok('Zahlung gelöscht',pays()==1)
        L.first.click();h.wait_for_timeout(300);h.evaluate("document.querySelector('#cfOk').click()");h.wait_for_timeout(1900);ok('Vorlesehilfe: Aktivieren reicht',pays()==2)
        h.locator('.kxr',has_text='Einkauf').locator('[data-ked]').click();h.wait_for_timeout(200);h.click('#kaDel');h.wait_for_timeout(300);ok('Löschfrage liegt über dem Fenster','Ausgabe löschen?' in h.inner_text('#cfT'));h.click('#cfDlg .no');h.wait_for_timeout(150);ok('Abbrechen behält sie',h.is_visible('#kaDlg') and 'trips/lofoten/comments/e1' in S.DB);h.click('#kaDel');h.wait_for_timeout(200);h.click('#cfOk',delay=150);h.wait_for_timeout(700);ok('Ausgabe: kurzes Tippen löscht nicht','trips/lofoten/comments/e1' in S.DB and h.is_visible('#cfDlg'));h.click('#cfOk',delay=1400);h.wait_for_timeout(1900);ok('Ausgabe gelöscht','trips/lofoten/comments/e1' not in S.DB and not h.is_visible('#kaDlg'))
        h.context.close()
    b.close()
print(bad);srv.shutdown()
