import os,sys,json
sys.path.insert(0,'.')
# Ausgaben mit Punkten auf der Karte verknüpfen, Betrag pro Person
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8858);B='http://127.0.0.1:8858/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();REV={'name':'Café Kjellern'}
def rt(r):
    u=r.request.url;H={'access-control-allow-origin':'*'}
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'photon' in u:return r.fulfill(status=200,content_type='application/json',headers=H,body=json.dumps({'features':[{'properties':REV if 'reverse' in u else {'name':'Munch-Museet <b>','city':'Oslo','country':'Norwegen','osm_value':'museum'},'geometry':{'coordinates':[10.755,59.906]}}]}))
    if 'frankfurter' in u:return r.fulfill(status=200,content_type='application/json',headers=H,body=json.dumps([{"quote":"NOK","rate":10.0}]))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    def host(w,hh,mob,cs):
        h=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.on('dialog',lambda d:d.accept());h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);return h
    for w,hh,mob,cs in [(1366,900,False,'light'),(390,844,True,'dark'),(360,740,True,'light')]:
        S.DB.clear();h=host(w,hh,mob,cs);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700);print(w,cs)
        X=lambda c,p=None:(p or h).evaluate('c=>X(c)',c);exps=lambda:[v for v in S.DB.values() if v.get('t')=='#exp']
        X("P.crew=['Robin','Pauline','Tom'];const s=route()[3];s.name='Fram-Museum';s.role='museum';s.needp=25;s.npcur='EUR';s.need='Tickets';s.u=Date.now();save()");h.wait_for_timeout(500);sid=X("route()[3].id")
        # vom Punkt aus: alles vorausgefüllt
        X(f"openSheet('{sid}')");h.wait_for_timeout(400);h.locator('[data-xnew]').scroll_into_view_if_needed();h.click('[data-xnew]');h.wait_for_timeout(400)
        ok('vom Punkt aus vorausgefüllt',h.input_value('#kaAmt')=='25' and h.input_value('#kaTi')=='Fram-Museum' and h.inner_text('#kaAmtT')=='Betrag pro Person' and 'Fram-Museum' in h.inner_text('#kaPl') and h.locator('#kaCat .on').inner_text()=='Ausflüge & Eintritt',(h.input_value('#kaAmt'),h.inner_text('#kaPer')))
        ok('pro Person wird hochgerechnet','× 4 = 100,00' in h.inner_text('#kaPer'));h.click('#kaFor [data-kf="Tom"]');ok('ohne Tom','× 3 = 75,00' in h.inner_text('#kaPer'),h.inner_text('#kaPer'));h.click('#kaFor [data-kf="Tom"]');h.evaluate("document.querySelector('#kaDlg .box').scrollTop=0");h.wait_for_timeout(500);h.screenshot(path=O+f'ort_dlg_{w}.png')
        h.click('#kaForm .ok');h.wait_for_timeout(600);E=exps();ok('gespeichert: 100 € für vier, mit Punkt',len(E)==1 and E[0]['amt']==100 and len(E[0]['fw'])==4 and E[0]['pl']['id']==sid,E[0].get('pl'))
        ok('steht am Punkt','100,00' in h.inner_text('#sheet') and 'Fram-Museum' in h.inner_text('#sheet .sxp'));h.locator('.sxp').scroll_into_view_if_needed();h.screenshot(path=O+f'ort_punkt_{w}.png');h.click('[data-xnew]');h.wait_for_timeout(200);ok('zweite Ausgabe ohne Vorschlagspreis',h.input_value('#kaAmt')=='');h.click('#kaDlg [data-dx]');X("closeSheet()")
        # aus der Kasse: Punkt wählen
        h.click('[data-tab=kasse]');h.wait_for_timeout(300);ok('Liste nennt den Ort',h.inner_text('.kxp').strip()=='Fram-Museum');h.click('[data-knew]');h.wait_for_timeout(200);h.fill('#kaAmt','300');h.select_option('#kaCur','NOK');h.wait_for_timeout(300);h.click('[data-plch]');h.wait_for_timeout(300);n=h.locator('#plList .blr').count();ok('Auswahl zeigt die Punkte im Trip',n>=8,n);h.screenshot(path=O+f'ort_wahl_{w}.png')
        h.fill('#plQ','munch');h.wait_for_timeout(800);ok('Suche findet Orte','Munch-Museet <b>' in h.inner_text('#plList') and 'Museum' in h.inner_text('#plList'),h.inner_text('#plList').replace('\n',' '));h.locator('#plList .blr').first.click();h.wait_for_timeout(200);ok('Ort übernommen, Titel gleich mit','Munch' in h.inner_text('#kaPl') and h.input_value('#kaTi').startswith('Munch') and h.locator('#kaCat .on').inner_text()=='Ausflüge & Eintritt');h.click('#kaForm .ok');h.wait_for_timeout(600)
        ok('freier Ort gespeichert',any(e.get('pl',{}).get('n')=='Munch-Museet <b>' and 'id' not in e['pl'] for e in exps()));ok('eigenes Zeichen auf der Karte',h.locator('.xpm').count()==1)
        ok('nichts läuft aus dem Bild',h.evaluate('document.documentElement.scrollWidth<=innerWidth'));h.locator('#vKasse').screenshot(path=O+f'ort_kasse_{w}.png')
        h.locator('[data-kpl]',has_text='Munch').click();h.wait_for_timeout(1900);ok('Ort antippen: Karte springt hin und zeigt die Ausgabe',h.locator('.xpop').count()==1 and '30,00' in h.inner_text('.xpop'),h.locator('.xpop').all_inner_texts());h.screenshot(path=O+f'ort_karte_{w}.png')
        h.click('[data-xpl]');h.wait_for_timeout(300);ok('weitere Ausgabe am selben Ort','Munch' in h.inner_text('#kaPl'));h.click('[data-plx]');ok('Ort entfernen',h.locator('.kplb[data-plch]').count()==1)
        # auf der Karte antippen
        h.fill('#kaAmt','8');h.fill('#kaTi','');h.click('[data-plch]');h.wait_for_timeout(200);h.click('#plMap');h.wait_for_timeout(700);ok('Karte zum Antippen offen',h.is_visible('#bpickBar') and not h.is_visible('#kaDlg'));q=h.evaluate("(()=>{const R=e=>document.querySelector(e).getBoundingClientRect(),m=R('.mapbox'),b=R('#bpickBar'),x=R('#bpickNo'),t=R('#bpickBar .tx');return[b.left>=m.left&&b.right<=m.right&&b.top>=m.top,x.right<=b.right&&x.bottom<=b.bottom&&x.width>=44,t.right<=x.left,[...document.querySelectorAll('.bar2>*,#fsBtn')].every(e=>getComputedStyle(e).visibility==='hidden')]})()");ok('Leiste liegt sauber in der Karte, andere Knöpfe weg',all(q),q);m=h.locator('#map').bounding_box();h.mouse.click(m['x']+m['width']*.3,m['y']+m['height']*.75);h.wait_for_timeout(900);ok('angetippter Ort mit Namen',h.is_visible('#kaDlg') and 'Café Kjellern' in h.inner_text('#kaPl') and h.input_value('#kaTi')=='Café Kjellern' and h.input_value('#kaAmt')=='8',h.inner_text('#kaPl'))
        h.click('[data-plch]');h.click('#plMap');h.wait_for_timeout(500);h.keyboard.press('Escape');h.wait_for_timeout(300);ok('Escape kommt zurück, Eingaben bleiben',h.is_visible('#kaDlg') and h.input_value('#kaAmt')=='8' and not h.is_visible('#bpickBar'))
        h.click('[data-plch]');h.click('#plMap');h.wait_for_timeout(500);X(f"openSheet('{sid}')");h.wait_for_timeout(300);ok('bestehenden Punkt auf der Karte antippen verknüpft ihn','Fram-Museum' in h.inner_text('#kaPl') and X('sel')is None)
        h.click('#kaPerS [data-kper="1"]');h.check('#kaOwn');ok('einzeln aufteilen rechnet auf die Summe um',h.input_value('#kaAmt')=='32' and not h.is_visible('#kaPerS') and 'genau auf' in h.inner_text('#kaShr .sum'),h.input_value('#kaAmt'));h.click('#kaForm .ok');h.wait_for_timeout(500);ok('gespeichert',any(e['amt']==32 and e['pl'].get('id')==sid for e in exps()))
        # Punkt gelöscht: Ausgabe behält Name und Lage
        X(f"drop('{sid}');save()");h.wait_for_timeout(500);h.click('[data-tab=kasse]');ok('Punkt gelöscht: Ausgaben bleiben mit Ort',len(exps())==3 and h.locator('.kxp',has_text='Fram-Museum').count()==2 and h.locator('.xpm').count()==2)
        # Suchergebnis und Lokale auf der Karte
        X("poiIdx.set('p1',{id:'p1',name:'Bakeri',kind:'Bäckerei',g:'food',lat:59.9,lng:10.7})");h.evaluate("(()=>{const d=document.createElement('div');d.id='tt';d.innerHTML=X(\"poiPopup(poiIdx.get('p1'))\");document.querySelector('#map').appendChild(d)})()");ok('Lokale haben „Ausgabe eintragen“',h.locator('#tt [data-kapoi]').count()==1);h.evaluate("document.querySelector('#tt [data-kapoi]').click()");h.wait_for_timeout(300);ok('… und füllen aus',h.input_value('#kaTi')=='Bakeri' and h.locator('#kaCat .on').inner_text()=='Essen & Trinken');h.click('#kaDlg [data-dx]');h.evaluate("document.querySelector('#tt').remove()")
        X("P.kasseOn=false;save()");h.wait_for_timeout(400);X("openSheet(route()[2].id)");h.wait_for_timeout(300);ok('Kasse aus: nichts davon auf der Karte',h.locator('.xpm').count()==0 and h.locator('[data-xnew]').count()==0 and 'kapoi' not in X("poiPopup(poiIdx.get('p1'))"));X("closeSheet();P.kasseOn=true;save()");h.wait_for_timeout(400)
        if w==390:
            S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};f=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page();f.on('pageerror',lambda e:bad.append('crew '+str(e)[:200]));f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1700);X("setMe('Robin')",f);f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(400);id2=X("route()[2].id",f);X(f"openSheet('{id2}')",f);f.wait_for_timeout(300);f.click('[data-xnew]');f.wait_for_timeout(300);f.fill('#kaAmt','12');f.click('#kaForm .ok');f.wait_for_timeout(600);ok('Crew trägt am Punkt ein',any(e.get('pl',{}).get('id')==id2 and e['payer']=='Robin' for e in exps()) and '12,00' in f.inner_text('#sheet'));f.context.close()
        h.context.close()
    b.close()
print(bad);srv.shutdown()
