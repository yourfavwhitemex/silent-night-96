import sys; sys.path.insert(0, 'tests')
# where the run starts: location allowed / refused / slow / remembered, against a fake map server
import asyncio, json, re, urllib.parse
from playwright.async_api import async_playwright
from osmnet import moved, sub
URL='http://localhost:8765/index.html'
ST="({loc:LOC.state,home:HOME.name,pole:!!HOME.pole,mode:S.mode,wait:!!S.wait,R:R.name,osm:OSM.on,kit:R.kit,tour:TOUR.map(r=>r.name),n:S.targets,houses:houses.length})"
async def page(b,geo,perm,pre='',delay=0,mapdelay=0):
    kw=dict(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True)
    if geo: kw['geolocation']={'latitude':geo[0],'longitude':geo[1]}
    if perm: kw['permissions']=['geolocation']
    c=await b.new_context(**kw); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  ERR',e))
    await pg.add_init_script("localStorage.setItem('sn96_tut','1');"+pre)
    if delay: await pg.add_init_script("const g=navigator.geolocation.getCurrentPosition.bind(navigator.geolocation);navigator.geolocation.getCurrentPosition=(a,b,o)=>setTimeout(()=>g(a,b,o),%d);"%delay)
    async def h(r):
        u=r.request.url
        if 'localhost' in u: return await r.continue_()
        J=lambda o:r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(o))
        if 'bigdatacloud' in u: return await J({'city':'Palmdale'})
        if r.request.method!='POST': return await r.abort()
        q=urllib.parse.unquote(r.request.post_data[5:])
        if 'around' in q: return await J({'elements':[]})
        if mapdelay: await asyncio.sleep(mapdelay)
        a=list(map(float,re.search(r'\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',q).groups())); return await J(moved(sub,(a[0]+a[2])/2,(a[1]+a[3])/2))
    await pg.route('**/*',h); await pg.goto(URL); return c,pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); AV=(34.58,-118.12)
        c,pg=await page(b,AV,True); await pg.wait_for_timeout(5500); print('allowed title',await pg.evaluate(ST)); await pg.screenshot(path='out/st_town.png'); await pg.touchscreen.tap(195,700); await pg.wait_for_timeout(2500); print('  play',await pg.evaluate(ST)); await pg.goto(URL); await pg.wait_for_timeout(1500); print('  reload',await pg.evaluate("[HOME.name,PICK]")); await c.close()
        c,pg=await page(b,None,False); await pg.wait_for_timeout(5500); print('refused title',await pg.evaluate(ST),await pg.evaluate("[LOC.why,PICK]")); await pg.screenshot(path='out/st_pole.png'); await pg.touchscreen.tap(195,560); await pg.wait_for_timeout(2500); print('  play',await pg.evaluate(ST)); await pg.evaluate("(()=>{P.inv=999;for(const e of enemies)e.cd=99})()"); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/st_pole_play.png'); await pg.keyboard.press('KeyC'); await pg.wait_for_timeout(1300); await pg.screenshot(path='out/st_pole_ck.png')
        await pg.evaluate("S.left=0;nightClear()"); await pg.wait_for_timeout(7000); await pg.screenshot(path='out/st_pole_route.png'); await pg.wait_for_timeout(1500); print('  next',await pg.evaluate("[S.mode,R.name,S.night]")); await c.close()
        c,pg=await page(b,AV,True,pre="localStorage.setItem('sn96_town','{\"off\":true}');"); await pg.wait_for_timeout(5500); print('said no before, asked again',await pg.evaluate(ST)); await c.close()
        c,pg=await page(b,AV,True,pre="window.__n=0;const g0=navigator.geolocation.getCurrentPosition.bind(navigator.geolocation);navigator.geolocation.getCurrentPosition=(a,b,o)=>{ if(!window.__n++) setTimeout(()=>b({code:3}),500); else g0(a,b,o); };"); await pg.wait_for_timeout(6000); print('first fix times out, second works',await pg.evaluate("window.__n"),await pg.evaluate(ST)); await c.close()
        c,pg=await page(b,AV,True,delay=4000,mapdelay=2); await pg.wait_for_timeout(3300); await pg.touchscreen.tap(195,700); await pg.wait_for_timeout(400); print('early tap',await pg.evaluate(ST)); await pg.screenshot(path='out/st_wait.png'); await pg.wait_for_timeout(8500); print('  then',await pg.evaluate(ST)); await c.close()
        c,pg=await page(b,AV,True,delay=6000); await pg.wait_for_timeout(3300); await pg.touchscreen.tap(195,700); await pg.wait_for_timeout(300); await pg.touchscreen.tap(195,700); await pg.wait_for_timeout(5500); print('skip wait: still at pole mid-run',await pg.evaluate(ST),await pg.evaluate("LOC.pending")); await c.close()
        c,pg=await page(b,AV,True,pre="localStorage.setItem('sn96_town',JSON.stringify({look:'CITY',name:'OLDTOWN',asked:true,lat:41.88,lon:-87.63,city:'CHICAGO'}));"); await pg.wait_for_timeout(5500); print('old saved pick ignored',await pg.evaluate(ST)); await c.close()
        await b.close()
if __name__=='__main__': asyncio.run(main())
