import os,sys
sys.path.insert(0,'.')
# Abstimmung bearbeiten: Frage, Antworten, Enddatum; Stimmen bleiben bei ihrer Antwort
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8865);B='http://127.0.0.1:8865/';bad=[];O=os.environ.get('OUT','out')+'/'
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
    for w,cs in[(390,'dark'),(320,'light'),(1200,'light')]:
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':820},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(600);print(w,cs)
        X=lambda c:h.evaluate('c=>X(c)',c);PO=lambda:[v for k,v in S.DB.items() if '/polls/' in k][0];VO=lambda:sorted((v['who'],v['v']) for k,v in S.DB.items() if '/votes/' in k)
        X("P.crew=['Pauline','Tom'];P.polls=[{id:'q1',q:'Wohin am Dinstag?',opts:['Strand','Berg','Museum'],until:'',closed:false,who:me,at:Date.now()}];save()");h.wait_for_timeout(500)
        S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};C=[]
        for n,i in(('Pauline',1),('Tom',2)):
            f=b.new_context(viewport={'width':390,'height':800}).new_page();f.on('pageerror',lambda e:bad.append(str(e)[:250]));f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1500);f.evaluate("n=>X('setMe(\"'+n+'\")')",n);f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.click('[data-tab=crew]');f.wait_for_timeout(300)
            ok(n+' sieht kein Bearbeiten',f.locator('[data-pedit]').count()==0);f.locator('.popt').nth(i).click();f.wait_for_timeout(400);C.append(f)
        P0,T0=C;h.wait_for_timeout(400);h.click('[data-tab=crew]');h.wait_for_timeout(300);h.locator('.popt').nth(1).click();h.wait_for_timeout(400);ok('Ausgangslage',VO()==[('Pauline',1),('Schmül',1),('Tom',2)],VO())
        # Umbenennen, Frage, Datum
        h.locator('.poll').scroll_into_view_if_needed();h.screenshot(path=O+f'abst_karte_{w}.png');h.click('[data-pedit]');h.wait_for_timeout(400);R=h.locator('#poOpts .lrow');ok('Fenster vorausgefüllt',h.inner_text('#poT')=='Abstimmung bearbeiten' and h.input_value('#poQ')=='Wohin am Dinstag?' and [R.nth(i).locator('input').input_value() for i in range(3)]==['Strand','Berg','Museum'] and h.locator('.pon').all_inner_texts()==['2 Stimmen','1 Stimme'],h.locator('.pon').all_inner_texts())
        h.fill('#poQ','Wohin am Dienstag?');R.nth(1).locator('input').fill('Bergtour');ok('Hinweis beim Umbenennen',h.locator('.pon').first.inner_text()=='2 Stimmen zählen dann für diesen Text');h.screenshot(path=O+f'abst_edit_{w}.png')
        h.fill('#poUntil','2020-01-01');h.click('#poOk');h.wait_for_timeout(100);ok('Vergangenes Datum abgelehnt','Vergangenheit' in h.inner_text('#poErr'));h.fill('#poUntil','2031-05-01');h.click('#poOk');h.wait_for_timeout(500)
        ok('gespeichert, Stimmen unverändert',PO()['q']=='Wohin am Dienstag?' and PO()['opts']==['Strand','Bergtour','Museum'] and PO()['until']=='2031-05-01' and len(VO())==3 and len([k for k in S.DB if '/polls/' in k])==1,PO())
        # erste Antwort ohne Stimmen weg, neue dazu: Stimmen bleiben bei ihrer Antwort, ohne Rückfrage
        h.click('[data-pedit]');h.wait_for_timeout(300);R.nth(0).locator('[data-pox]').click();h.click('#poAdd');R.nth(2).locator('input').fill('Sauna');h.click('#poOk');h.wait_for_timeout(500);t=[x.replace('\n',' ') for x in h.locator('.popt').all_inner_texts()]
        ok('keine Rückfrage, Stimmen richtig',h.locator('.dlg.show').count()==0 and 'Bergtour' in t[0] and '67 %' in t[0] and 'Museum' in t[1] and '33 %' in t[1] and 'Sauna' in t[2] and '0 %' in t[2],(t,PO()))
        P0.wait_for_timeout(400);ok('Crew sieht eigene Stimme richtig',P0.locator('.popt.mine').inner_text().startswith('Bergtour') and T0.locator('.popt.mine').inner_text().startswith('Museum'))
        T0.locator('.popt').nth(2).click();T0.wait_for_timeout(500);ok('Stimme für die neue Antwort',T0.locator('.popt.mine').inner_text().startswith('Sauna') and ('Tom',3) in VO(),VO())
        # Antwort mit Stimmen weg: Rückfrage
        h.wait_for_timeout(300);h.click('[data-pedit]');h.wait_for_timeout(300);R.nth(0).locator('[data-pox]').click();h.click('#poOk');h.wait_for_timeout(400);t=h.inner_text('#cfDlg');ok('Rückfrage nennt Betroffene','2 Stimmen entfernen?' in t and 'Pauline und Schmül müssen' in t,t);h.screenshot(path=O+f'abst_frage_{w}.png')
        h.click('#cfDlg .no');h.wait_for_timeout(200);ok('Abbrechen lässt alles, Fenster bleibt offen',len(VO())==3 and h.is_visible('#pollDlg'));h.click('#poOk');h.wait_for_timeout(300);h.click('#cfOk');h.wait_for_timeout(600)
        ok('nur die betroffenen Stimmen weg',VO()==[('Tom',3)] and PO()['opts']==['Museum','Sauna'],(VO(),PO()));P0.wait_for_timeout(400);ok('Pauline wird wieder gefragt',P0.locator('.poll.todo').count()==1 and P0.locator('.popt.mine').count()==0)
        ok('mindestens zwei Antworten',(h.click('[data-pedit]'),h.wait_for_timeout(300),R.nth(0).locator('[data-pox]').click(),R.count())[3]==2);h.click('#poNo')
        h.click('[data-pnew]');h.wait_for_timeout(300);ok('Neue Abstimmung wieder leer',h.inner_text('#poT')=='Neue Abstimmung' and h.input_value('#poQ')=='' and h.inner_text('#poOk')=='Abstimmung starten');h.fill('#poQ','Zweite?');R.nth(0).locator('input').fill('Ja');R.nth(1).locator('input').fill('Nein');h.click('#poOk');h.wait_for_timeout(400);ok('neu angelegt',len([k for k in S.DB if '/polls/' in k])==2)
        ok('nichts läuft aus dem Bild',h.evaluate('document.documentElement.scrollWidth<=innerWidth'));h.reload();h.wait_for_timeout(500);[f.context.close() for f in C];h.context.close()
    b.close()
print(bad);srv.shutdown()
