import sys; sys.path.insert(0, 'tests')
# the whole game with the keyboard only, plus when the takeoff cutscene plays
import asyncio, json, re, urllib.parse
from playwright.async_api import async_playwright
from osmnet import moved, sub
AV=(34.6874,-118.1543)
async def page(b,loc,w=1280,h=720,mapdelay=0,tut=True,touch=False):
    kw=dict(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch)
    if touch: kw['device_scale_factor']=2
    if loc: kw.update(geolocation={'latitude':AV[0],'longitude':AV[1],'accuracy':10},permissions=['geolocation'])
    c=await b.new_context(**kw); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  ERR',e)); 
    if tut: await pg.add_init_script("localStorage.setItem('sn96_tut','1')")
    async def f(r):
        u=r.request.url
        if 'localhost' in u: return await r.continue_()
        if r.request.method!='POST': return await r.abort()
        q=urllib.parse.unquote(r.request.post_data[5:]); a=re.search(r'\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',q)
        if mapdelay: await asyncio.sleep(mapdelay)
        try: await r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(moved(sub,(float(a[1])+float(a[3]))/2,(float(a[2])+float(a[4]))/2) if a else {'elements':[]}))
        except Exception: pass
    await pg.route('**/*',f); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(4500); return c,pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); K=lambda pg,*k:pg.keyboard.press(*k); sh=lambda pg,n:pg.screenshot(path=f'out/kb_{n}.png'); M="[S.mode,PANEL.open,NAV.i]"
        c,pg=await page(b,True); await sh(pg,'title')
        await K(pg,'ArrowDown'); await pg.wait_for_timeout(150); print('down',await pg.evaluate("[NAV.i,navItems()[NAV.i][0]===btns.p_garage]")); await K(pg,'Enter'); await pg.wait_for_timeout(200); await K(pg,'ArrowDown'); await K(pg,'ArrowRight'); await pg.wait_for_timeout(150); await sh(pg,'garage'); print('garage',await pg.evaluate(M)); await K(pg,'Escape'); await pg.wait_for_timeout(100); await K(pg,'ArrowUp'); await pg.wait_for_timeout(100); print('back',await pg.evaluate(M))
        await K(pg,'Space'); await pg.wait_for_timeout(1500); print('play, location on ->',await pg.evaluate("[S.mode,HOME.name]")); await pg.wait_for_timeout(7500); print('  after cutscene',await pg.evaluate("[S.mode,R.name,OSM.on,!!MINE]"))
        await pg.evaluate("P.inv=999;for(const e of enemies)e.cd=99;0"); await pg.keyboard.down('ArrowLeft'); await pg.keyboard.down('Shift'); await pg.wait_for_timeout(500); print('steer+boost',await pg.evaluate("[P.boosting,P.h<-1.6]")); await sh(pg,'play'); await pg.keyboard.up('ArrowLeft'); await pg.keyboard.up('Shift')
        await K(pg,'KeyF'); await K(pg,'KeyQ'); await pg.wait_for_timeout(120); print('flare, loop',await pg.evaluate("[P.flares,P.loopT>0]")); await K(pg,'KeyC'); await pg.wait_for_timeout(1500); await sh(pg,'cockpit'); await K(pg,'Escape'); await pg.wait_for_timeout(150); await sh(pg,'pause'); print('pause',await pg.evaluate(M))
        await K(pg,'Enter'); await pg.wait_for_timeout(100); print('resume',await pg.evaluate(M)); await pg.evaluate("S.view='overhead';S.left=0;nightClear()"); await pg.wait_for_timeout(8800); await K(pg,'ArrowUp'); await pg.wait_for_timeout(100); await sh(pg,'shop'); print('shop',await pg.evaluate(M)); await K(pg,'ArrowDown'); await K(pg,'Enter'); await pg.wait_for_timeout(600); print('next night',await pg.evaluate("[S.mode,S.night]"))
        await pg.evaluate("gameOver('TEST')"); await pg.wait_for_function('S.overT>1.1'); await sh(pg,'over'); await K(pg,'ArrowDown'); await K(pg,'Enter'); await pg.wait_for_timeout(300); print('over -> title',await pg.evaluate(M)); await c.close()
        c,pg=await page(b,False); await K(pg,'Space'); await pg.wait_for_timeout(500); print('no location ->',await pg.evaluate("[S.mode,R.name]")); await c.close()
        c,pg=await page(b,True); await K(pg,'Space'); await pg.wait_for_timeout(700); await K(pg,'Space'); await pg.wait_for_timeout(600); print('skipped',await pg.evaluate("[S.mode,R.name]")); await c.close()
        c,pg=await page(b,True,mapdelay=9); await K(pg,'Space'); await pg.wait_for_timeout(1000); print('slow map: cutscene already playing',await pg.evaluate("[S.mode,OSM.state]")); await pg.wait_for_timeout(8500); print('  then',await pg.evaluate("[S.mode,OSM.on,+TO.wait.toFixed(1)]")); await c.close()
        c,pg=await page(b,True,390,844,tut=False,touch=True); await pg.touchscreen.tap(195,620); await pg.wait_for_timeout(900); print('phone',await pg.evaluate("[S.mode,touchUI()]")); await pg.touchscreen.tap(195,400); await pg.wait_for_timeout(900); print('  tap skips; tutorial on',await pg.evaluate("[S.mode,TUT.on,touchUI()]")); await sh(pg,'phone'); await pg.touchscreen.tap(8,46); await pg.wait_for_timeout(300); await sh(pg,'phonepause'); print('  pause',await pg.evaluate("S.mode")); await c.close(); await b.close()
asyncio.run(main())
