import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        await pg.evaluate("PICK.asked=true"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(2600)
        await pg.evaluate("(()=>{__G().P.inv=0; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1; __S.view='cockpit'; __S.camTr=null;})()")
        await pg.wait_for_timeout(400)
        for i,k in enumerate([0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88]):
            await pg.evaluate(f"(()=>{{ const P=__G().P; P.loopT={k}; }})()"); await pg.wait_for_timeout(40)
            await pg.screenshot(path=f'out/ckl_{i}.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
