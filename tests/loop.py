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
        await pg.evaluate("(()=>{__G().P.inv=0; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
        await pg.keyboard.down('ArrowUp'); await pg.wait_for_timeout(1200); await pg.keyboard.up('ArrowUp')
        print('after climb', await pg.evaluate("[__G().P.az, PA()]"))
        await pg.screenshot(path='out/lp_high.png')
        await pg.keyboard.down('ArrowDown'); await pg.wait_for_timeout(2000); await pg.keyboard.up('ArrowDown')
        print('after dive', await pg.evaluate("[__G().P.az, PA()]"))
        await pg.screenshot(path='out/lp_low.png')
        # missile on our tail, then loop
        await pg.evaluate("(()=>{const P=__G().P; __G().missiles.push({x:P.x-Math.cos(P.h)*90,y:P.y-Math.sin(P.h)*90,h:P.h,sp:100,alt:PA(),life:6,near:false});})()")
        await pg.wait_for_timeout(200)
        sc0 = await pg.evaluate("__S.score")
        await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(520)
        print('mid loop', await pg.evaluate("[__G().P.loopT, PA(), __G().P.shook, __G().P.boost]"))
        await pg.screenshot(path='out/lp_mid.png')
        await pg.wait_for_timeout(1400)
        print('after loop', await pg.evaluate("[__G().P.loopT, __G().P.hp, __S.score, __S.stats.loops]"), 'score before', sc0)
        await pg.keyboard.press('KeyC'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(450); await pg.screenshot(path='out/lp_ck_mid.png')
        await pg.wait_for_timeout(900); await pg.keyboard.down('ArrowUp'); await pg.wait_for_timeout(800); await pg.screenshot(path='out/lp_ck_climb.png'); await pg.keyboard.up('ArrowUp')
        print(errs[:5]); await b.close()
asyncio.run(main())
