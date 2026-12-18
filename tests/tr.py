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
        await pg.evaluate("__S.mode='pause'")
        for k in ['star','diamonds','clock']:
            await pg.evaluate(f"(()=>{{__S.trans='{k}'; __S.iris=0.45; __S.irisTarget=0.45; __S.mode='play'; }})()")
            await pg.wait_for_timeout(60); await pg.evaluate("__S.mode='pause'"); await pg.screenshot(path=f'out/tr_{k}.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
