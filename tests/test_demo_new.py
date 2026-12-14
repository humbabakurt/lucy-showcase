import asyncio, os, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=8766
srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1"],cwd=ROOT+"/docs",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
ok=0; bad=[]
def chk(name,cond,info=""):
    global ok
    if cond: ok+=1
    else: bad.append(name+" "+str(info)); print("FAIL",name,info)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/opt/google/chrome/chrome'),args=['--mute-audio'])
    ctx=await b.new_context(viewport={'width':1280,'height':800},locale='en-US')
    pg=await ctx.new_page()
    errs=[];ext=[]
    pg.on('console',lambda m: errs.append(m.text) if m.type in('error','warning') else None)
    pg.on('pageerror',lambda e: errs.append('PAGEERROR '+str(e)))
    pg.on('request',lambda r: ext.append(r.url) if not (r.url.startswith('http://127.0.0.1:%d'%PORT) or r.url.startswith('data:')) else None)
    await pg.goto('http://127.0.0.1:%d/index.html'%PORT)
    await pg.wait_for_function('window.__ready===true')
    T=lambda s: pg.locator('[data-testid="%s"]'%s)
    chk('9 tabs', await pg.locator('nav button').count()==9)
    # What's new
    await pg.click('nav button[data-tab="new"]')
    chk('banner live v9', 'Live in Lucy v9' in await T('new-banner').inner_text() and 'EXAMPLE' in await T('new-banner').inner_text())
    await T('choice').first.click(); await T('choice').first.click()
    chk('choice flow', 'nothing is booked' in await pg.inner_text('#nwChat'))
    await pg.select_option('#nwSel','20'); chk('badge green', await T('live-badge').get_attribute('data-state')=='g')
    await pg.select_option('#nwSel','180'); chk('badge yellow', await T('live-badge').get_attribute('data-state')=='y')
    await pg.select_option('#nwSel','540'); chk('badge red', await T('live-badge').get_attribute('data-state')=='r')
    await pg.select_option('#nwSel','-1'); chk('badge grey', await T('live-badge').get_attribute('data-state')=='n')
    road=await T('roadmap').inner_text()
    chk('roadmap v9 live, no v9.1 items', 'live in v9' in road and 'Robots' not in road and 'development' not in road)
    # Appointments
    await pg.click('nav button[data-tab="appt"]')
    n0=await T('slot').count(); await T('slot').first.click()
    chk('slot booked', await T('slot').count()==n0-1 and 'bookings 1' in await pg.inner_text('#apStats'))
    await T('ap-approve').click(); chk('approval needed then applied','Nothing else was changed' in await pg.inner_text('#apSugBox'))
    await T('ap-cancel').click(); chk('cancel counted','cancellations 1' in await pg.inner_text('#apStats'))
    await pg.click('#apSug'); chk('suggest highlights 3', await pg.locator('#apGrid button.sug').count()==3)
    # Purchase
    await pg.click('nav button[data-tab="buy"]'); await T('by-run').click()
    chk('3 sellers', await T('by-row').count()==3)
    rej=await T('by-rej').inner_text(); chk('rejects shown with reasons', 'warning list' in rej and 'bot protection' in rej)
    out=await T('by-out').inner_text(); chk('unknown shown, not invented','unknown' in out)
    await pg.select_option('#byCtry','AT'); chk('AT: shop D rejected','does not ship to AT' in await T('by-rej').inner_text())
    chk('no buy button', await pg.locator('#tab-buy button',has_text='Buy').count()==0)
    # Sector
    await pg.click('nav button[data-tab="sect"]')
    chk('10 sectors', await pg.locator('#scSel option').count()==10)
    await T('fb-x').click(); await T('sc-gen').click(); chk('suggestion pending', 'FAQ' in await T('sc-sug').inner_text())
    await T('sc-approve').click(); chk('v3 version', 'v3' in await T('sc-ver').inner_text())
    await T('sc-restore').first.click(); chk('restore', 'current' in await T('sc-ver').inner_text())
    # Cameras
    await pg.click('nav button[data-tab="cam"]')
    chk('simulated stated', 'SIMULATED' in await pg.inner_text('#tab-cam'))
    await T('cam-c1').click(); chk('light off by chat','Done' in await T('cam-chat').inner_text())
    await T('cam-c3').click(); chk('critical needs approval', await T('cam-ap1').count()==1 and 'LOCKED' in (await T('door-state').inner_text()).upper() or 'locked' in (await T('door-state').inner_text()))
    await T('cam-ap1').click(); await T('cam-code').fill('0000'); await T('cam-ap2').click()
    chk('wrong code keeps locked','locked' in await T('door-state').inner_text())
    await T('cam-c3').click(); await T('cam-ap1').click()
    code=(await pg.inner_text('#cmAppr')).split('screen:')[1].strip().split()[0]
    await T('cam-code').fill(code); await T('cam-ap2').click()
    chk('two-step unlock','unlocked' in await T('door-state').inner_text())
    # languages
    for lg,word in (('de','Termine'),('tr','Terminler'),('en','Appointments')):
        await pg.click('.lang button[data-lang="%s"]'%lg)
        chk('tab label '+lg, word in await pg.locator('nav button[data-tab="appt"]').inner_text())
    await pg.click('.lang button[data-lang="tr"]'); await pg.click('nav button[data-tab="cam"]')
    chk('tr sim', 'SİMÜLEYDİ' in await pg.inner_text('#tab-cam'))
    # mobile
    m=await b.new_context(viewport={'width':390,'height':844},locale='en-US'); mp=await m.new_page()
    await mp.goto('http://127.0.0.1:%d/index.html'%PORT); await mp.wait_for_function('window.__ready===true')
    for tab in ('new','appt','buy','sect','cam'):
        await mp.click('nav button[data-tab="%s"]'%tab)
        sw=await mp.evaluate('document.documentElement.scrollWidth'); chk('mobile no overflow '+tab, sw<=392, sw)
    await mp.click('nav button[data-tab="buy"]'); await mp.click('#byRun')
    chk('mobile purchase rows stacked', await mp.evaluate("document.querySelectorAll('#byOut tr:not(:first-child)').length>=3 && getComputedStyle(document.querySelector('#byOut td')).display!='table-cell'"))
    chk('mobile purchase no overflow', await mp.evaluate('document.documentElement.scrollWidth')<=392 and await mp.evaluate("document.querySelector('#byOut .tablewrap').scrollWidth<=document.querySelector('#byOut .tablewrap').clientWidth+1"))
    chk('no console errors', not errs, errs[:3]); chk('no external requests', not ext, ext[:3])
    await b.close()
try: asyncio.run(main())
finally: srv.terminate()
print('PASSED',ok,'FAILED',len(bad)); sys.exit(1 if bad else 0)
