# the world-map flight: a bot flies every leg of the tour, then time runs out, pause/resume, no map file, and frame cost on a slow phone
import asyncio, json
from playwright.async_api import async_playwright
URL = 'http://localhost:8765/index.html'
BOT = "window.__bot=setInterval(()=>{if(S.mode!=='fly'||FLY.arrive)return;const n=flyNext(),[dx,dy]=flyD(FLY.x,FLY.y,n.x,n.y),L=Math.hypot(dx,dy)||1;joy={id:1,x0:60,y0:300,x:60+dx/L*22,y:300+dy/L*22};if(!n.end&&L<24)input.drop=true;if(FLY.mis.some(m=>!m.lost&&Math.hypot(m.x-FLY.x,m.y-FLY.y)<44)){if(P.boost>.3)input.loop=true;else input.flare=true}},30)"
async def page(b, loc=None, block=None, thr=0):
    kw = dict(viewport={'width': 390, 'height': 844}, device_scale_factor=3, has_touch=True, is_mobile=True)
    if loc: kw.update(geolocation={'latitude': loc[0], 'longitude': loc[1]}, permissions=['geolocation'])
    c = await b.new_context(**kw); pg = await c.new_page(); pg.on('pageerror', lambda e: print('  ERR', str(e)[:300]))
    await pg.add_init_script("localStorage.setItem('sn96_tut','1')")
    await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url or (block and block in r.request.url) else r.continue_())
    await pg.goto(URL); await pg.wait_for_timeout(4200); await pg.evaluate("startFromMenu(false)"); await pg.wait_for_timeout(500); return c, pg
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, loc in (('Lancaster', (34.69, -118.15)), ('Auckland', (-36.85, 174.76)), ('North Pole', None)):
            c, pg = await page(b, loc); await pg.evaluate(BOT)
            # step the clock by hand: a whole tour in seconds
            r = await pg.evaluate("""async()=>{const out=[];S.bossDue=-1;for(let leg=0;leg<TOUR.length-1;leg++){S.mode='play';S.left=0;const a=R.city;nightClear();let g=0;while(S.mode!=='fly'&&g++<400)update(.05);if(S.mode!=='fly'){out.push([a,'no flight',S.mode]);break}const ways=FLY.ways.map(w=>w.c.n);let hits=0,h0=0,n=0;while(S.mode==='fly'&&n++<4000){if(n%2===0){const q=flyNext(),[dx,dy]=flyD(FLY.x,FLY.y,q.x,q.y),L=Math.hypot(dx,dy)||1;joy={id:1,x0:60,y0:300,x:60+dx/L*22,y:300+dy/L*22};if(!q.end&&L<24)input.drop=true;if(FLY.mis.some(m=>!m.lost&&Math.hypot(m.x-FLY.x,m.y-FLY.y)<44)){if(P.boost>.3)input.loop=true;else input.flare=true}}if(FLY.inv>1.5&&!h0){hits++;h0=1}if(!FLY.inv)h0=0;update(1/30)}out.push([a+' > '+R.city,S.mode,FLY.L|0,(FLY.t).toFixed(1)+'/'+FLY.T.toFixed(0),FLY.got+'/'+ways.length,ways.join(', '),'hits '+hits,FLY.late?'LATE':'']);joy=null}return out}""")
            print(name); [print('  ', q) for q in r]; await c.close()
        c, pg = await page(b, (34.69, -118.15)); r = await pg.evaluate("""()=>{S.left=0;nightClear();while(S.mode!=='fly')update(.05);for(let i=0;i<20;i++)update(.05);pauseGame();const p=S.mode,x=FLY.x;update(.05);const still=FLY.x===x;resumeGame();const m=S.mode;const s0=S.score;let n=0;while(S.mode==='fly'&&n++<5000){joy={id:1,x0:0,y0:0,x:-22,y:Math.sin(n/30)*22};update(1/30)}return [p,still,m,S.mode,FLY.late,R.city,'hp '+P.hp]}"""); print('pause, then time runs out', r)
        await pg.evaluate("S.mode='play';S.left=0;nightClear();while(S.mode!=='fly')update(.05);pauseGame()"); await pg.wait_for_timeout(300); await pg.screenshot(path='out/fly_pause.png'); await pg.evaluate("toTitle()"); await pg.wait_for_timeout(500); print('quit to title', await pg.evaluate("[S.mode,FLY.on]")); await c.close()
        c, pg = await page(b, (34.69, -118.15), block='geo/'); print('no map file', await pg.evaluate("(()=>{S.left=0;nightClear();for(let i=0;i<140;i++)update(.05);return [WM.ready,S.mode,R.city,S.night]})()")); await c.close()
        c, pg = await page(b, (34.69, -118.15)); cd = await c.new_cdp_session(pg); await cd.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        ms = "(async(n)=>{const a=[];for(let i=0;i<n;i++){await new Promise(r=>requestAnimationFrame(r));const t=performance.now();S.lastDt=1/30;update(1/30);render();a.push(performance.now()-t)}a.sort((x,y)=>x-y);return ['median '+a[n>>1].toFixed(1)+' ms','95% '+a[n*.95|0].toFixed(1)+' ms','max '+a[n-1].toFixed(1)+' ms']})(150)"
        print('4x slower CPU, town', await pg.evaluate(ms)); await pg.evaluate("S.left=0;nightClear();while(S.mode!=='fly')update(.05)"); print('4x slower CPU, map ', await pg.evaluate(ms)); await b.close()
if __name__ == '__main__': asyncio.run(main())
