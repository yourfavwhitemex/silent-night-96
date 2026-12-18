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
        await pg.evaluate("(()=>{__G().P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1; __S.view='overhead';})()")
        for i,k in enumerate([0, 0.2, 0.4, 0.6, 0.75, 0.88, 1.0]):
            await pg.evaluate(f"(()=>{{ __S.view='overhead'; __S.camTr={{to:'overhead', t:{k}*1000, T:1000}}; }})()")
            await pg.wait_for_timeout(250); await pg.screenshot(path=f'out/cr_{i}.png')
        await pg.evaluate("__S.camTr=null; __S.view='overhead'")
        await pg.keyboard.press('KeyC'); 
        for i in range(4): await pg.wait_for_timeout(280); await pg.screenshot(path=f'out/crl_{i}.png')
        print('view', await pg.evaluate("[__S.view, !!__S.camTr]"))
        print(errs[:3]); await b.close()
asyncio.run(main())
