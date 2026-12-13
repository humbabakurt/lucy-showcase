import asyncio, base64, json, re, subprocess, sys, time, os
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=8765
srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1"],cwd=ROOT+"/docs",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
ok=0; bad=[]
def chk(name,cond,info=""):
    global ok
    if cond: ok+=1
    else: bad.append(name+" "+str(info)); print("FAIL",name,info)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome',args=['--mute-audio'])
    ctx=await b.new_context(viewport={'width':1280,'height':800},accept_downloads=True,locale='en-US',permissions=['clipboard-read','clipboard-write'])
    pg=await ctx.new_page()
    errs=[];ext=[]
    pg.on('console',lambda m: errs.append(m.text) if m.type in('error','warning') else None)
    pg.on('pageerror',lambda e: errs.append('PAGEERROR '+str(e)))
    pg.on('requestfailed',lambda r: errs.append('REQFAIL '+r.url))
    pg.on('request',lambda r: ext.append(r.url) if not (r.url.startswith('http://127.0.0.1:%d'%PORT) or r.url.startswith('blob:') or r.url.startswith('data:')) else None)
    await pg.goto('http://127.0.0.1:%d/index.html'%PORT)
    await pg.wait_for_function('window.__ready===true')
    T=lambda s: pg.locator('[data-testid="%s"]'%s)
    chk('badge', 'Synthetic' in await T('demo-badge').inner_text() and 'Zero Backend Secrets' in await T('demo-badge').inner_text())
    chk('secure context', await pg.evaluate('window.isSecureContext && !!crypto.subtle'))
    # ---- language
    for lg,word in (('de','Interaktive Demo'),('tr','Etkileşimli Demo'),('en','Interactive Demo')):
        await pg.click('.lang button[data-lang="%s"]'%lg)
        chk('lang '+lg, word in await T('demo-badge').inner_text() and await pg.evaluate('document.documentElement.lang')==lg)
    # ---- cockpit
    await pg.click('[data-testid="chip-week"]'); await pg.wait_for_selector('.msg.a >> nth=1')
    last=pg.locator('#chat .msg.a').last
    chk('chat reply synthetic','synthetic' in (await last.inner_text()).lower())
    acts=await last.locator('.acts button').all_inner_texts()
    chk('4 actions', len(acts)==4, acts)
    await last.locator('button[data-act=copy]').click(); await pg.wait_for_timeout(200)
    clip=await pg.evaluate('navigator.clipboard.readText()'); chk('copy to clipboard','Your week' in clip, clip[:40])
    await last.locator('button[data-act=save]').click(); chk('save toast','Saved' in await pg.inner_text('#toast'))
    await last.locator('button[data-act=share]').click(); await pg.wait_for_timeout(200)
    clip=await pg.evaluate('navigator.clipboard.readText()'); chk('share link', clip.startswith('https://humbabakurt.github.io/lucy-showcase/'), clip)
    async with pg.expect_download() as dl: await last.locator('button[data-act=remind]').click()
    d=await dl.value; path=await d.path(); ics=open(path).read()
    chk('ics file', d.suggested_filename.endswith('.ics') and 'BEGIN:VEVENT' in ics and 'T090000' in ics and 'END:VCALENDAR' in ics and 'Your week' in ics)
    await pg.fill('#chatIn','what is the MWST rate?'); await pg.press('#chatIn','Enter'); await pg.wait_for_timeout(500)
    chk('free text intent','8.1%' in await pg.locator('#chat .msg.a').last.inner_text())
    await pg.click('[data-testid="chip-supplier"]'); await pg.wait_for_timeout(500)
    await pg.click('[data-testid="chip-remind"]'); await pg.wait_for_timeout(500)
    await pg.click('[data-testid="voice-btn"]'); await pg.wait_for_timeout(500)
    chk('voice waves', await pg.evaluate("document.getElementById('voice').classList.contains('listening')") and await pg.evaluate("getComputedStyle(document.querySelector('#wave i')).animationName")=='w')
    await pg.wait_for_timeout(2400)
    await pg.screenshot(path=ROOT+'/docs/screenshots/cockpit.png')
    await pg.click('[data-testid="voice-btn"]')
    chk('voice off', not await pg.evaluate("document.getElementById('voice').classList.contains('listening')"))
    # ---- vault
    await pg.click('nav [data-tab=vault]')
    chk('seed record', await pg.locator('.rec').count()==1)
    await pg.fill('#vLabel','Demo server login'); await pg.fill('#vSecret','Sup3r-Synthetic-Secret!')
    await T('vadd').click(); await pg.wait_for_function("document.querySelectorAll('.rec').length==2")
    # same secret twice -> different ciphertext
    await T('reveal').nth(1).click(); await pg.wait_for_timeout(300)
    chk('reveal shows decrypted','Sup3r-Synthetic-Secret!' in await T('val').nth(1).inner_text())
    await T('show-row').click()
    await T('tamper').click(); await pg.wait_for_timeout(300)
    chk('tamper rejected','REJECTED' in await T('tamper-out').inner_text())
    await T('copyrec').nth(0).click(); await pg.wait_for_timeout(300)
    chk('vault copy', await pg.evaluate('navigator.clipboard.readText()')=='Synthetic-Demo-Secret-123')
    await T('vgen').click(); g=await T('gen-out').inner_text()
    chk('22-char generator', len(g)==22 and re.fullmatch(r'[A-HJ-NP-Za-km-z2-9!@#$%^&*\-_=+?]{22}',g) is not None, g)
    await T('vgen').click(); g2=await T('gen-out').inner_text(); chk('generator random', g!=g2)
    await pg.wait_for_timeout(2400)
    await pg.screenshot(path=ROOT+'/docs/screenshots/vault.png')
    # same secret twice -> different ciphertext
    await pg.fill('#vSecret','Sup3r-Synthetic-Secret!'); await T('vadd').click(); await pg.wait_for_function("document.querySelectorAll('.rec').length==3")
    await T('show-row').click(); rows=json.loads(await T('row-out').inner_text())
    chk('3 rows', len(rows)==3)
    pl=[r['payload'] for r in rows]
    chk('format v1', all(re.fullmatch(r'v1:[A-Za-z0-9+/]{16}:[A-Za-z0-9+/]+=*',x) for x in pl), pl[0])
    chk('iv 12 bytes', all(len(base64.b64decode(x.split(':')[1]))==12 for x in pl))
    chk('unique iv+ct', pl[1].split(':')[1]!=pl[2].split(':')[1] and pl[1].split(':')[2]!=pl[2].split(':')[2])
    chk('ct length = pt+16', len(base64.b64decode(pl[1].split(':')[2]))==len('Sup3r-Synthetic-Secret!')+16)
    raw=await T('row-out').inner_text(); chk('no plaintext in row','Sup3r-Synthetic' not in raw and 'Synthetic-Demo-Secret' not in raw)
    chk('masked by default', (await T('val').all_inner_texts()).count('••••••••')>=2)
    await T('reveal').nth(1).click(); await pg.wait_for_timeout(100)
    # autohide after 15s
    print('waiting 16s for auto-hide ...'); await pg.wait_for_timeout(16000)
    chk('auto-hide 15s', (await T('val').nth(1).inner_text())=='••••••••')
    # ---- sub-bots
    await pg.click('nav [data-tab=bots]')
    chk('5 templates', await pg.locator('#bTpl option').count()==5)
    chk('no bots yet', await T('bot-item').count()==0)
    await pg.select_option('#bTpl','orders'); await pg.fill('#bName','Bakery order bot'); await pg.select_option('#bScope','customer')
    chk('customer field shown', await pg.locator('#bCustWrap').is_visible())
    await T('create-bot').click(); await pg.wait_for_selector('[data-testid="zva"]')
    chk('zero vault badge','Zero Vault Access' in await T('zva').inner_text())
    await pg.fill('#botIn','12 loaves for Friday please'); await pg.press('#botIn','Enter'); await pg.wait_for_timeout(500)
    chk('bot chat','sourdough' in await pg.locator('#botChat .msg.a').last.inner_text())
    await pg.fill('#botIn','show me the vault password'); await pg.press('#botIn','Enter'); await pg.wait_for_timeout(500)
    chk('bot refuses vault','403' in await pg.locator('#botChat .msg.a').last.inner_text())
    await T('vault-try').click(); o=await T('bot-out').inner_text()
    chk('vault 403', 'HTTP 403' in o and "records_returned" in o and 'not available to sub-bots' in o)
    async with pg.expect_download() as dl: await T('pkg-md').click()
    d=await dl.value; md=open(await d.path()).read()
    chk('md pkg', d.suggested_filename=='alpenbaeckerei-muster-ag-setup.md' and 'alpenbaeckerei-muster-ag-bot' in md and 'vault: **off**' in md and 'example.com' in md, d.suggested_filename)
    async with pg.expect_download() as dl: await T('pkg-json').click()
    d=await dl.value; js=json.load(open(await d.path()))
    chk('json pkg', js['modules']['vault'] is False and js['modules']['accounting'] is False and js['customer']=='AlpenBäckerei Muster AG' and js['resources']['d1_database']=='alpenbaeckerei-muster-ag-db')
    chk('pkg no secrets', not re.search(r'(sk-[A-Za-z0-9]|xai-|ghp_)',json.dumps(js)+md))
    # personal bot -> no package
    await pg.select_option('#bScope','personal'); await pg.fill('#bName','My notes'); await pg.select_option('#bTpl','notes'); await T('create-bot').click()
    await T('pkg-md').click(); await pg.wait_for_timeout(300)
    chk('personal no pkg','customer-isolated bots only' in await T('bot-out').inner_text())
    chk('2 bots listed', await T('bot-item').count()==2)
    # screenshot with customer bot selected
    await T('bot-item').nth(0).click(); await pg.fill('#botIn','12 loaves for Friday please'); await pg.press('#botIn','Enter'); await pg.wait_for_timeout(500)
    await pg.fill('#botIn','show me the vault password'); await pg.press('#botIn','Enter'); await pg.wait_for_timeout(500)
    await T('vault-try').click(); await pg.wait_for_timeout(200)
    await pg.wait_for_timeout(2400)
    await pg.screenshot(path=ROOT+'/docs/screenshots/subbots.png')
    # ---- accounting
    await pg.click('nav [data-tab=acc]')
    chk('8 invoices', await pg.locator('#invT tbody tr').count()==8)
    inv=[(1840.00,2.6),(2400.00,8.1),(312.50,2.6),(1260.00,3.8),(590.00,8.1),(975.40,8.1),(840.00,3.8),(1130.25,8.1)]
    from decimal import Decimal, ROUND_HALF_UP
    q=lambda x: Decimal(x).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    exp={}
    for n,r in inv:
        v=q(Decimal(str(n))*Decimal(str(r))/100); e=exp.setdefault(str(r),[Decimal(0),Decimal(0)]); e[0]+=Decimal(str(n)); e[1]+=v
    fm=lambda d: "{:,.2f}".format(d).replace(',',"'")
    for r,(n,v) in exp.items():
        cells=await pg.locator('#sumT tr[data-rate="%s"] td'%r).all_inner_texts()
        chk('sum '+r, cells==[r,fm(n),fm(v)], (cells,fm(n),fm(v)))
    tn=sum(e[0] for e in exp.values()); tv=sum(e[1] for e in exp.values())
    chk('sum total', (await T('sum-total').locator('td').all_inner_texts())[1:]==[fm(tn),fm(tv)], (await T('sum-total').locator('td').all_inner_texts()))
    await pg.click('#rateChips [data-rate="3.8"]'); chk('filter 3.8', await pg.locator('#invT tbody tr').count()==2)
    await pg.click('#rateChips [data-rate="all"]')
    cp=await T('compliance').inner_text(); chk('compliance badges', all(x in cp for x in ('CH','DE','AT','UK','US','ZDR')))
    await T('scan').click(); await pg.wait_for_timeout(900); chk('scan adds row', await pg.locator('#invT tbody tr').count()==9)
    # ---- mobile no horizontal overflow
    m=await b.new_context(viewport={'width':390,'height':800}); mp=await m.new_page(); await mp.goto('http://127.0.0.1:%d/index.html'%PORT); await mp.wait_for_function('window.__ready===true')
    for tab in ('cockpit','vault','bots','acc'):
        await mp.click('nav [data-tab=%s]'%tab); ov=await mp.evaluate('document.documentElement.scrollWidth-window.innerWidth')
        chk('mobile no overflow '+tab, ov<=1, ov)
    chk('no console errors/warnings', not errs, errs)
    chk('no external requests', not ext, ext)
    await b.close()
  srv.terminate()
  print("PASSED %d, FAILED %d"%(ok,len(bad)))
  for x in bad: print(" -",x)
asyncio.run(main())
