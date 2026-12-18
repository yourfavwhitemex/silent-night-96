import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        await pg.evaluate("PICK.asked=true"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(2600)
        await pg.evaluate("(()=>{__G().P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1; __S.view='overhead';})()")
        print('anim loaded', await pg.evaluate("!!ANIM.im && ANIM.m.k"))
        await pg.screenshot(path='out/an_fly.png')
        await pg.evaluate("(()=>{ const P=__G().P; P.loopT=0.001; P.boost=1; })()")
        # freeze loop progress at several points
        for i,k in enumerate([0.1, 0.3, 0.45, 0.6, 0.75, 0.9]):
            await pg.evaluate(f"(()=>{{ const P=__G().P; P.loopT={k}; __S.mode='pause'; }})()"); await pg.wait_for_timeout(120)
            await pg.evaluate("__S.mode='play'"); await pg.screenshot(path=f'out/an_loop{i}.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
