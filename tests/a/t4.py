import os
import json,sys
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8790);B='http://127.0.0.1:8790/';errs=[]
MOCK=open('mock.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':860}).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200)
    print('login shown',h.is_visible('#loginDlg'))
    h.fill('#liMail','schmuel@example.com');h.fill('#liPw','falsch');h.click('#loginForm .ok');h.wait_for_timeout(300);print('err',h.inner_text('#liErr'))
    h.fill('#liPw','geheim');h.click('#loginForm .ok');h.wait_for_timeout(1500)
    print('banner',h.inner_text('#banner')[:120].replace('\n',' | '))
    h.click('#newTrip');h.fill('#tName','Lofoten 2027');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    h.click('#pinBtn');h.mouse.click(900,450);h.wait_for_timeout(300);h.fill('#fName','Hamburg Hbf');h.fill('#fArr','2027-08-14');h.click('#fOk');h.wait_for_timeout(300)
    h.keyboard.press('Escape');h.click('#pinBtn');h.mouse.click(650,250);h.wait_for_timeout(300);h.fill('#fName','Kopenhagen');h.fill('#fArr','2027-08-15');h.click('#fOk');h.wait_for_timeout(800)
    h.click('[data-leg]');h.fill('#lgNum','ICE 380');h.fill('#lgDep','08:14');h.fill('#lgArr','13:02');h.click('#legForm .ok');h.wait_for_timeout(800)
    print('leg badge',h.inner_text('.lnum'))
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.fill('#pText','Handy');h.fill('#pLinks .ln >> nth=0','Interrail für iPhone');h.fill('#pLinks .lu >> nth=0','apps.apple.com/app/interrail');h.click('#pLinks [data-ladd]');h.fill('#pLinks .lu >> nth=1','play.google.com/store/apps/details?id=interrail');h.click('#pWho [data-w="?"]');h.click('#pAddBtn');h.wait_for_timeout(800);print('host hint',h.inner_text('#pOpenHint')[:80].replace('\n',' | '),'tab',h.inner_text('#packCount'))
    print('db keys',sorted(set(k.split('/')[2] if k.count('/')>=2 else 'trip' for k in DB)))
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');print('share url',url);h.click('#sNo')
    f=b.new_context(viewport={'width':390,'height':844}).new_page();setup(f,'F')
    f.goto(url);f.wait_for_timeout(2000)
    print('friend names',f.eval_on_selector_all('#nNames button','e=>e.map(x=>x.innerText)'))
    f.click('#nNames button >> nth=0');f.wait_for_timeout(300);f.click('[data-av="bear"]');f.click('#avOk');f.wait_for_timeout(600)
    print('friend share hidden',f.is_hidden('#shareBtn'),'route',f.eval_on_selector_all('#tl .stop h3','e=>e.map(x=>x.textContent)'))
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.wait_for_timeout(200);print('friend sees link',f.eval_on_selector_all('.plink','e=>e.map(x=>x.innerText+" "+x.href)'),'hint',f.inner_text('#pOpenHint')[:60].replace('\n',' | '));f.screenshot(path=os.environ.get('OUT','out')+'/p_friend.png',full_page=True);cb=f.locator('#pList [data-chk]').first;cb.click();f.wait_for_timeout(200);print('dlg',f.is_visible('#chkDlg'),f.inner_text('#ckP'),'checked',cb.is_checked());f.screenshot(path=os.environ.get('OUT','out')+'/p_ck.png');f.click('#ckNo');f.wait_for_timeout(150);print('after no',cb.is_checked());cb.click();f.click('#ckOk');f.wait_for_timeout(200);print('after yes',f.locator('#pList [data-chk]').first.is_checked());f.locator('#pList [data-chk]').first.click();f.wait_for_timeout(150);print('uncheck no dlg',f.is_visible('#chkDlg'),f.locator('#pList [data-chk]').first.is_checked());f.click('[data-tab="route"]');f.click('#fsBtn');f.wait_for_timeout(500);print('fs map',f.evaluate('()=>{const r=document.querySelector(".mapbox").getBoundingClientRect();return [r.width,r.height]}'));f.screenshot(path=os.environ.get('OUT','out')+'/p_fs.png');f.click('#fsBtn');f.wait_for_timeout(300);print('fs off',f.evaluate('()=>document.body.classList.contains("fs")'))
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.fill('#pText','Badelatschen');f.click('#pAddBtn');f.wait_for_timeout(300)
    f.click('[data-tab="route"]');f.click('#pinBtn');f.mouse.click(250,200);f.wait_for_timeout(300);f.fill('#fName','Tivoli');f.fill('#fArr','2027-08-15');f.click('#fOk');f.wait_for_timeout(1500)
    h.wait_for_timeout(1200)
    print('host sugs live',h.evaluate("()=>document.getElementById('kSug').textContent"))
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.wait_for_timeout(300);print('host has Badelatschen','Badelatschen' in h.inner_text('#pList'))
    h.click('[data-tab="crew"]');h.wait_for_timeout(300);print('host crew',h.eval_on_selector_all('.mate h3','e=>e.map(x=>x.innerText.replace(/\\n/g," "))'))
    # host accepts suggestion
    h.click('[data-tab="route"]');h.click('#sugs [data-acc]');h.wait_for_timeout(300);h.click('#fOk');h.wait_for_timeout(1500)
    f.wait_for_timeout(1000);print('friend route after accept',f.eval_on_selector_all('#tl .stop h3','e=>e.map(x=>x.textContent)'))
    # host deletes pack item from friend
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.wait_for_timeout(200)
    h.locator('#pList li',has_text='Badelatschen').locator('[data-pedit]').click();h.click('#peDel');h.wait_for_timeout(1500)
    f.click('[data-tab="pack"]');f.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");f.wait_for_timeout(800);print('friend still has Badelatschen','Badelatschen' in f.inner_text('#pList'))
    f.screenshot(path='f.png');h.click('[data-tab="route"]');h.wait_for_timeout(300);h.screenshot(path='h.png')
    h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.locator('#pList li',has_text='Handy').locator('[data-pedit]').click();h.wait_for_timeout(200);print('edit links',h.eval_on_selector_all('#peLinks input','e=>e.map(x=>x.value)'));h.click('#peWho [data-w="Robin"]');h.click('#peForm .ok');h.wait_for_timeout(1200)
    f.wait_for_timeout(800);print('friend hint after assign',repr(f.inner_text('#pOpenHint')),f.inner_text('#pList li:has-text("Handy") .whos'))
    b.close()
print(errs);srv.shutdown()
