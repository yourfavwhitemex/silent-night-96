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
        await pg.evaluate("(()=>{__G().P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
        clip={'x':390*0.55*1,'y':844*0.62,'width':390*0.45,'height':844*0.38}
        await pg.screenshot(path='out/btn_idle.png', clip=clip)
        await pg.keyboard.down('KeyB'); await pg.keyboard.press('KeyF'); await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(300)
        await pg.evaluate("__S.aimBest=true; __G().P.dropCD=0.12")
        await pg.screenshot(path='out/btn_act.png', clip=clip); await pg.keyboard.up('KeyB')
        print(errs[:3]); await b.close()
asyncio.run(main())
