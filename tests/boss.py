import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, timezone_id='America/Los_Angeles'); pg = await ctx.new_page(); await pg.add_init_script("localStorage.setItem('sn96_tut','1')")
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        await pg.evaluate("PICK.asked=true"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(600)
        # boss fight test
        await pg.evaluate("(()=>{__G().P.inv=999; spawnBoss(); const B=__S.boss; B.x=__G().P.x+Math.cos(__G().P.h)*40; B.y=__G().P.y+Math.sin(__G().P.h)*40; B.h=__G().P.h;})()")
        await pg.wait_for_timeout(1500); await pg.screenshot(path='out/bo_1.png')
        hp0 = await pg.evaluate("__S.boss.hp")
        for i in range(6):
            await pg.evaluate("(()=>{const B=__S.boss, P=__G().P; P.x=B.x-Math.cos(P.h)*30; P.y=B.y-Math.sin(P.h)*30; B.h=P.h; P.dropCD=0;})()")
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(700)
        hp1 = await pg.evaluate("__S.boss ? __S.boss.hp : -1"); print('boss hp', hp0, '->', hp1)
        await pg.screenshot(path='out/bo_2.png')
        await pg.evaluate("bossHit(99, __S.boss.x, __S.boss.y, 'TEST')"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path='out/bo_3.png'); await pg.wait_for_timeout(1500)
        print('after kill', await pg.evaluate("JSON.stringify({boss:!!__S.boss, cookies:__S.cookies, bosses:__S.stats.bosses})"))
        # clear night -> route -> shop
        await pg.evaluate("__S.left=0; nightClear()"); await pg.wait_for_timeout(8600)
        print('mode', await pg.evaluate("__S.mode"))
        await pg.keyboard.press('Digit1'); await pg.keyboard.press('Digit4'); await pg.wait_for_timeout(300)
        print('shop', await pg.evaluate("JSON.stringify({U:__S.U, c:__S.cookies, maxhp:__G().P.maxhp})"))
        await pg.screenshot(path='out/bo_shop.png')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500)
        print('mode', await pg.evaluate("__S.mode+' night '+__S.night"))
        # jump to last stop and clear -> ending
        await pg.evaluate("__S.night = TOUR.length; startNight(); __S.mode='play'; __S.left=0; nightClear()"); await pg.wait_for_timeout(5400)
        print('mode', await pg.evaluate("__S.mode"))
        await pg.wait_for_function('S.endT>4.3'); await pg.screenshot(path='out/bo_end.png')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500)
        print('after ending', await pg.evaluate("__S.mode+' night '+__S.night+' '+R.name"))
        print(errs[:5]); await b.close()
asyncio.run(main())
