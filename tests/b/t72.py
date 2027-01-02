# Statistik: Filter (gereist/geplant, Jahr, Reise, Mitreisende), Länderkarte mit Patches, Abzeichen
import os,sys,datetime as dt
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8873);B='http://127.0.0.1:8873/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();GEO=[True]
def rt(r):
    u=r.request.url
    if 'laender.json' in u and not GEO[0]:return r.abort()
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
T0=dt.date.today();d=lambda n:(T0+dt.timedelta(days=n)).isoformat()
# alt = vorbei, lauf = gerade unterwegs (Halte mit Datum), neu = geplant
DATA="""(()=>{const g=(id,ti,a,b,S,cr)=>cleanTrip({id,title:ti,start:a,end:b,host:'Schmül',crew:cr,stops:S.map((x,i)=>({id:id+i,name:x[0],lat:x[1],lng:x[2],mode:x[3],nights:x[4]||0,role:x[5]||'stop',cc:x[6],arr:x[7]||'',order:i+1,u:1}))});
T.trips=[g('alt','Berlin <b>fett</b>','%s','%s',[['Würzburg',49.8,9.93,'train',0,'start','DE'],['Berlin',52.52,13.4,'train',2,'goal','DE']],['Tom']),
g('lauf','Nordkap','%s','%s',[['Hamburg',53.55,9.99,'train',0,'start','DE','%s'],['Kopenhagen',55.67,12.56,'train',1,'stay','DK'],['Narvik',68.43,17.42,'bus',4,'stay','NO','%s'],['Oslo',59.91,10.75,'flight',2,'stay','NO','%s'],['Hamburg',53.55,9.99,'car',0,'goal','DE','%s']],['Pauline','Tom']),
g('neu','Kapstadt','%s','%s',[['Frankfurt',50.03,8.57,'flight',0,'start','DE'],['Kapstadt',-33.92,18.42,'car',5,'goal','ZA']],['Pauline'])].filter((t,i)=>KEEP.includes(i));render()})()"""%(d(-500),d(-498),d(-6),d(8),d(-6),d(-2),d(2),d(8),d(300),d(313))
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,cs,rm in[(390,'light','no-preference'),(320,'dark','reduce'),(1200,'light','no-preference')]:
        S.DB.clear();GEO[0]=True;h=b.new_context(viewport={'width':w,'height':780},is_mobile=w<800,has_touch=w<800,device_scale_factor=2,color_scheme=cs,reduced_motion=rm).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]')
        X=lambda c:h.evaluate('c=>X(c)',c);X('showTrips()')
        # nur geplant: kein Abzeichen, kein Hinweis
        X(DATA.replace('KEEP','[2]'));h.wait_for_timeout(300);ok('nichts gereist: kein neues Abzeichen',X("abAll().filter(b=>b.st==='on').length")==0 and h.locator('.sbn').count()==0)
        ok('geplante Abzeichen mit Reise',X("abAll().filter(b=>b.st==='pl').map(b=>b.id).sort().join()")=='aeq,eins,km1,kont,lang,stein,weit',X("abAll().filter(b=>b.st==='pl').map(b=>b.id+':'+b.tr.id).join()"))
        h.click('#stOpen');h.wait_for_timeout(900);ok('öffnet mit der Statistik',h.is_visible('#stKm'));ok('eine Reise: kein Jahr, keine Reisewahl',h.locator('[data-sfo=y],[data-sfo=t]').count()==0)
        h.click('[data-sfs=d]');h.wait_for_timeout(300);ok('Gereist noch leer, mit Ausweg','Noch nichts gereist' in h.inner_text('#stBody'));h.click('.sleer [data-sfreset]');h.wait_for_timeout(900);ok('alles anzeigen',h.locator('.lmf').count()==2);h.click('[data-dx=stDlg]')
        # jedes der neuen Abzeichen genau dann, wenn es soll
        r=X("""(()=>{const keep=T.trips,Y=+todayISO().slice(0,4)-1;let n=0;const tr=(a,b,S,crew)=>cleanTrip({id:'x'+n++,title:'x',start:a,end:b,host:'Schmül',crew:crew||[],stops:S.map((x,i)=>({id:'x'+n+'_'+i,name:'n',lat:x[0],lng:x[1],cc:x[2],mode:x[3]||'train',nights:x[4]||0,arr:x[5]||'',role:'stop',order:i+1,u:1}))});
          const ev=L=>{T.trips=L;const o=abAll().filter(b=>b.st==='on').map(b=>b.id);T.trips=keep;return o},H=[50,10,'DE'];
          const R=Array.from({length:10},(_,i)=>tr((Y-9+i)+'-03-01',(Y-9+i)+'-03-02',[H,[50.1,10,'DE']],['Tom']));
          return{juni:ev([tr(Y+'-06-01',Y+'-06-20',[H,[69,18,'NO','train',2,Y+'-06-05']])]),juliOhne:ev([tr(Y+'-06-20',Y+'-07-20',[H,[69,18,'NO']])]),aug:ev([tr(Y+'-08-01',Y+'-08-20',[H,[69,18,'NO','train',2,Y+'-08-05']])]),
           win:ev([tr((Y-1)+'-12-28',Y+'-01-03',[H,[71.1,25.8,'NO','train',2,(Y-1)+'-12-30']],['Tom'])]),dez:ev([tr((Y-1)+'-12-20',(Y-1)+'-12-31',[H,[48,16,'AT']])]),
           nz:ev([tr(Y+'-02-01',Y+'-05-20',[[40,-4,'ES','flight'],[-40.5,175.5,'NZ','flight'],[-54.8,-68.3,'AR'],[40,-100,'US'],[0.1,36,'KE'],[35,139,'JP']])]),zw:ev([tr(Y+'-02-01',Y+'-02-20',['AD','LI','MT','MC','SM','VA'].map((c,i)=>[43+i/9,7+i,c]))]),zw5:ev([tr(Y+'-02-01',Y+'-02-20',['AD','LI','MT','MC','SM'].map((c,i)=>[43+i/9,7+i,c]))]),
           wk:ev([tr(Y+'-02-01',Y+'-02-20',['DK','SE','NO','FI','IS'].map((c,i)=>[60,10+i,c]))]),zehn:ev(R),neun:ev(R.slice(1)),hat:ev(['03','05','07'].map(m=>tr(Y+'-'+m+'-01',Y+'-'+m+'-02',[H,[50.1,10,'DE']]))),eis:ev([tr(Y+'-02-01',Y+'-02-05',[H,[78.2,15.6,'NO']])]),nn:ev([tr((Y-3)+'-01-01',Y+'-01-01',[H,[50.1,10,'DE','train',1001]])])}})()""")
        has=lambda k,*I:all(i in r[k] for i in I);no=lambda k,*I:not any(i in r[k] for i in I)
        ok('Mitternachtssonne und Polarnacht',has('juni','sonne') and no('juni','nacht') and no('juliOhne','sonne') and no('aug','sonne','nacht') and has('win','nacht','kap') and no('win','sonne','eis'))
        ok('Silvester und allein',has('win','nye') and no('win','solo') and no('dez','nye') and has('dez','solo'),[r['win'],r['dez']])
        ok('Weltreise',has('nz','anti','sued','k6','nomad','zeit','insel','stein','aeq') and no('nz','eis','gruen'),r['nz']);ok('Länder-Sammlungen',has('zw','zwerg') and no('zw5','zwerg') and has('wk','wiki') and no('nz','wiki'))
        ok('zehn Reisen, dieselbe Person',has('zehn','r10','unz','team') and no('neun','r10','unz'));ok('Hattrick',has('hat','hat') and no('neun','hat'));ok('Spitzbergen, 1.001 Nächte',has('eis','eis','kap') and has('nn','n1001','nomad'),[r['eis'],r['nn']])
        # Legendäre: erst bei voller Zahl, nicht schon kurz davor
        g=X("""(()=>{const keep=T.trips,Y=+todayISO().slice(0,4)-1;let n=0;const tr=(a,b,S)=>cleanTrip({id:'y'+n++,title:'y',start:a,end:b,host:'Schmül',crew:[],stops:S.map((x,i)=>({id:'y'+n+'_'+i,name:'n',lat:x[0],lng:x[1],cc:x[2]||'DE',mode:x[3]||'flight',nights:0,role:'stop',order:i+1,u:1}))});
          const ev=L=>{T.trips=L;const o=abAll().filter(b=>b.st==='on'&&b.ra===2).map(b=>b.id);T.trips=keep;return o.join()},land=C=>tr(Y+'-01-01',Y+'-03-01',C.map((c,i)=>[i%2?10:10.01,10+i/100,c])),
          ST=[...new Set([...KONT.flatMap(k=>k[1].split(' ')),'AF','AM','AZ','BD','BH','BN','BT','CN','GE','ID','IL','IN','IQ','IR','JO','JP','KG','KH','KP','KR','KW','KZ','LA','LB','LK','MM','MN','MV','MY','NP','OM','PH','PK','PS','QA','SA','SG','SY','TH','TJ','TL','TM','TR','UZ','VN','YE','AE'])].filter(c=>!NOST.includes(c)),
          um=(m,end)=>tr(Y+'-01-01',end,[0,1,2,3].flatMap(r=>[-170,-85,0,85,170].map(l=>[l===0?1:2,l,'DE',m]))),hin=n2=>tr(Y+'-01-01',Y+'-01-20',Array.from({length:n2},(_,i)=>[i%2?60:-30,0,'DE','flight']));
          const o={n:ST.length,alle:ev([land(ST)]),fast:ev([land(ST.slice(1).concat('GL','HK','FO'))]),eu:ev([land(EUS)]),euFast:ev([land(EUS.slice(1))]),
           sieben:ev([land(['DE','JP','ZA','US','BR','AU']),tr(Y+'-04-01',Y+'-04-20',[[-54,-68,'AR'],[-64.8,-63,'']])]),sechs:ev([land(['DE','JP','ZA','US','BR','AU'])]),pole:ev([tr(Y+'-04-01',Y+'-04-20',[[50,8],[78.2,15.6,'NO']]),tr(Y+'-05-01',Y+'-05-20',[[50,8],[-66,-63,'']])]),
           zug80:ev([um('train',Y+'-03-15')]),zug90:ev([um('train',Y+'-04-15')]),flug:ev([um('flight',Y+'-03-15')]),jahr:ev([tr(Y+'-01-01',Y+'-12-'+((Y%4===0)?'30':'31'),[[50,8],[51,8]])]),jahrFast:ev([tr(Y+'-01-02',Y+'-12-'+((Y%4===0)?'30':'31'),[[50,8],[51,8]])]),
           hundert:ev(Array.from({length:100},()=>tr(Y+'-01-01',Y+'-01-02',[[50,8],[51,8]])))};return o})()""")
        ok('195 Staaten, 45 in Europa',g['n']==195 and 'w195' in g['alle'] and 'w195' not in g['fast'] and 'eu' in g['eu'].split(',') and 'eu' not in g['euFast'].split(','),g)
        ok('sieben Kontinente, Pole',g['sieben']=='k7' and g['sechs']=='' and g['pole']=='pole');ok('80 Tage nur ohne Flug und in der Zeit','t80' in g['zug80'] and 'ring' in g['zug80'] and 't80' not in g['zug90'] and g['flug']=='')
        ok('ein Jahr, hundert Reisen',g['jahr']=='j365' and g['jahrFast']=='' and g['hundert']=='r100')
        ok('57 verschiedene Abzeichen',X("new Set(abAll().map(b=>b.id)).size+new Set(abAll().map(b=>b.n)).size")==114)
        # alle drei
        X(DATA.replace('KEEP','[0,1,2]'));h.wait_for_timeout(300)
        q=X("""(()=>{const S=F=>{const D=statData({s:'',y:'',t:'',p:'',...F});return{km:D.km,done:D.done,st:D.stops,n:D.nights,d:D.days,L:D.L.map(t=>t.id).join(),C:[...D.C].map(([c,e])=>c+(e.past?'+':'-')).sort().join()}};return{a:S({}),d:S({s:'d'}),p:S({s:'p'}),pau:S({p:'pauline'}),lauf:S({t:'lauf'}),ld:S({t:'lauf',s:'d'}),beide:S({p:'Tom',t:'neu'})}})()""")
        a,dn,p=q['a'],q['d'],q['p'];ok('gereist + geplant = alles',abs(dn['km']+p['km']-a['km'])<1 and dn['st']+p['st']==a['st'] and dn['n']+p['n']==a['n'] and dn['d']+p['d']==a['d'] and abs(a['done']-dn['km'])<1,[dn,p])
        ok('laufende Reise: bis zum erreichten Halt',q['ld']['st']==3 and q['ld']['d']==7 and q['ld']['n']==3 and q['ld']['C']=='DE+,DK+,NO+',q['ld'])
        ok('Reise und Mitreisende',q['lauf']['L']=='lauf' and q['pau']['L']=='lauf,neu' and q['beide']['L']=='',[q['pau']['L'],q['beide']['L']])
        e=X("Object.fromEntries(abAll().map(b=>[b.id,b.st+(b.tr?':'+b.tr.id:'')]))")
        ok('Abzeichen',e['eins']=='on:alt' and e['pol']=='on:lauf' and e['aeq']=='pl:neu' and e['kont']=='pl:neu' and e['km1']=='on:lauf' and e['boden']=='' and e['lang']=='pl:lauf' and e['km40']=='',e)
        ok('Hinweis auf dem Knopf','neue Abzeichen' in h.inner_text('#stOpen') and 'Abzeichen' in h.inner_text('.sbm'),h.inner_text('.sbn'))
        h.click('#stOpen');h.wait_for_timeout(1500);ok('öffnet mit den Abzeichen, neue markiert',h.locator('.abk').count()==57 and h.locator('.abk.neu').count()==h.locator('.abk.on').count()>0);h.screenshot(path=O+f'abz_{w}_{cs}.png');ok('danach kein Hinweis mehr',h.locator('.sbn').count()==0)
        h.click('[data-ab=pol]');h.wait_for_timeout(300);ok('Einzelheiten','Freigeschaltet mit „Nordkap“' in h.inner_text('#abBox'));h.keyboard.press('Escape');h.wait_for_timeout(150);ok('Escape schließt nur das Abzeichen',h.locator('#abDlg.show').count()==0 and h.locator('#stDlg.show').count()==1)
        h.click('[data-ab=km40]');h.wait_for_timeout(200);t=h.inner_text('#abBox');ok('Fortschritt','von 40.075 km' in t and 'Mit deinen Plänen' in t,t.replace('\n',' '));h.click('[data-dx=abDlg]');h.wait_for_timeout(200)
        ok('jedes Abzeichen hat Infos',X("abAll().every(b=>(ABI[b.id]||'').length>20)&&Object.keys(ABI).length===57"))
        h.click('[data-ab=wiki]');h.wait_for_timeout(200);ok('Infofeld zeigt, was fehlt',h.locator('.abf li').count()==5 and h.locator('.abf li.on').count()==2 and 'Gut zu wissen' in h.inner_text('#abBox'),h.inner_text('#abBox').replace('\n',' '));h.click('[data-dx=abDlg]');h.wait_for_timeout(200)
        h.click('[data-stab=st]');h.wait_for_timeout(1400);ok('Karte: gereist voll, geplant schraffiert',h.locator('.lmw path.on').count()==3 and h.locator('.lmw path.pl').count()==1 and h.locator('.lmf').count()==4)
        V=lambda:[float(x) for x in h.get_attribute('.lmw>svg','viewBox').split()]
        v0=V();P=h.evaluate("[...document.querySelectorAll('.lmf')].map(e=>{const r=e.getBoundingClientRect(),q=document.querySelector('.lmw').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2,r.width,r.left>=q.left&&r.right<=q.right&&r.top>=q.top&&r.bottom<=q.bottom]})")
        ok('Patches auf der Karte überdecken sich nicht',all(x[3] for x in P) and all(((x[0]-y[0])**2+(x[1]-y[1])**2)**.5>=x[2]-1 for i,x in enumerate(P) for y in P[i+1:]),P)
        h.click('.patch[data-cc=ZA]');h.wait_for_timeout(1300);v1=V();t=h.inner_text('.lmi');ok('Patch antippen: Karte fährt hin',v1[2]<v0[2]/2 and 'Südafrika' in t and 'geplant' in t and 'Kapstadt' in t and h.get_attribute('.patch[data-cc=ZA]','aria-pressed')=='true',[v1[2],t.replace('\n',' ')])
        ok('Karte ist zu sehen',h.evaluate("(()=>{const r=document.querySelector('.lmw').getBoundingClientRect();return r.top>=document.querySelector('.sth').getBoundingClientRect().bottom-2&&r.top<innerHeight*.6})()"))
        h.click('.lmb');h.wait_for_timeout(1000);ok('zurück zu allen',abs(V()[2]-v0[2])<2);h.click('.lmb');h.wait_for_timeout(1000);ok('ganze Welt',V()[2]==20000);h.click('.lmb');h.wait_for_timeout(1000)
        h.evaluate("document.querySelector('.lmf[data-c=NO]').click()");h.wait_for_timeout(900);ok('Patch auf der Karte antippen','Norwegen' in h.inner_text('.lmi') and 'gesammelt' in h.inner_text('.lmi'))
        h.evaluate("document.querySelector('.lmw [data-c=SE]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");h.wait_for_timeout(900);ok('fremdes Land','Schweden · noch kein Halt' in h.inner_text('.lmi'))
        # Filter bedienen
        h.evaluate("document.querySelector('#stDlg .box').scrollTop=0");h.click('[data-sfo=t]');h.wait_for_timeout(200);ok('Namen werden nicht als HTML gelesen',h.locator('.stfo b').count()==0 and '<b>fett</b>' in h.inner_text('.stfo'));h.click('[data-sft=alt]');h.wait_for_timeout(1200)
        ok('einzelne Reise',h.inner_text('.sgrid .st b')=='1' and h.locator('.patch').count()==1 and h.locator('.stfp.on').count()==1)
        h.click('[data-sfo=p]');h.wait_for_timeout(200);ok('nur passende Mitreisende zur Wahl',h.locator('[data-sfp]').all_inner_texts()[1:]==['T\nTom'] or [x.split('\n')[-1] for x in h.locator('[data-sfp]').all_inner_texts()][1:]==['Tom'],h.locator('[data-sfp]').all_inner_texts())
        h.click('[data-sfp=Tom]');h.wait_for_timeout(300);h.click('[data-sfs=p]');h.wait_for_timeout(300);ok('nichts passt: klare Meldung','keine Reise' in h.inner_text('.sleer'));h.evaluate("document.querySelector('#stDlg .box').scrollTop=0");h.click('.stfx');h.wait_for_timeout(1200);ok('Filter zurückgesetzt',h.locator('.stfp.on').count()==0 and h.locator('.patch').count()==4)
        ok('Knopf außen zählt immer alles','3 Reisen' in h.inner_text('#stOpen').replace('\xa0',' '))
        h.evaluate("window.__n=0;new MutationObserver(()=>window.__n++).observe(document.getElementById('stBody'),{childList:true})");X('renderStats()');h.wait_for_timeout(100);ok('Abgleich zeichnet nicht neu',h.evaluate('window.__n')==0)
        X("T.trips=T.trips.filter(t=>t.id!=='neu');renderStats()");h.wait_for_timeout(1300);ok('Reise gelöscht: Karte folgt',h.locator('.lmf').count()==3)
        ok('nichts läuft aus dem Bild',h.evaluate("document.documentElement.scrollWidth<=innerWidth&&(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('#stDlg .box'))"));h.click('[data-dx=stDlg]')
        # ohne Netz: Patches bleiben, Karte fehlt ohne Fehler
        GEO[0]=False;X("GEO=null;geoP=null;LM=null;1");h.click('#stOpen');h.wait_for_timeout(700);ok('ohne Umrisse: Patches da, keine leere Karte',h.locator('.patch').count()==3 and not h.is_visible('.lmw'));h.context.close()
    b.close()
print(bad);srv.shutdown()
