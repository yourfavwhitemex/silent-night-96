import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, timezone_id='America/Los_Angeles'); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        await pg.evaluate("PICK.asked=true; PICK.look='SUBURBS'; PICK.lat=34.05; PICK.lon=-118.24; PICK.city='LOS ANGELES'; PICK.hint=null")
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(800)
        print('statics', await pg.evaluate("statics.length"), 'houses', await pg.evaluate("houses.length"), 'cars', await pg.evaluate("cars.length"))
        await pg.evaluate("(()=>{const P=__G().P; P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
        await pg.wait_for_timeout(1500); await pg.screenshot(path='out/cy_la.png')
        fps = await pg.evaluate("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<2000) requestAnimationFrame(f); else r(n/2)} requestAnimationFrame(f)})"); print('fps overhead', fps)
        await pg.keyboard.press('KeyC'); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/cy_la_ck.png')
        fps = await pg.evaluate("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<2000) requestAnimationFrame(f); else r(n/2)} requestAnimationFrame(f)})"); print('fps cockpit', fps)
        await pg.keyboard.press('KeyC')
        for i,tag in ((1,'tokyo'),(3,'prague'),(5,'chicago')):
            await pg.evaluate(f"(()=>{{__S.night={i}; startNight(); __S.mode='play'; const P=__G().P; P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;}})()")
            await pg.wait_for_timeout(1500); await pg.screenshot(path=f'out/cy_{tag}.png'); print(tag, await pg.evaluate("R.name"))
        print(errs[:5]); await b.close()
asyncio.run(main())
