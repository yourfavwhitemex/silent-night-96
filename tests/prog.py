import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, has_touch=True); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sn96_pick', JSON.stringify({asked:true,look:'AUTO'}))")
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500); await pg.screenshot(path='out/pg_load.png'); await pg.wait_for_timeout(3200)
        await pg.evaluate("PICK.asked=true; S.mode='title'"); await pg.wait_for_timeout(300); await pg.screenshot(path='out/pg_title.png')
        for pn in ['garage','trophies','daily']:
            await pg.evaluate(f"PROF.lvl=6; PROF.ach.flawless=1; PANEL.open='{pn}'"); await pg.wait_for_timeout(300); await pg.screenshot(path=f'out/pg_{pn}.png')
        await pg.evaluate("PANEL.open=null; PROF.skin='gold'; PROF.trail='aurora'; PROF.lvl=1; PROF.xp=200; PROF.ach={}")
        # first game -> tutorial
        await pg.evaluate("localStorage.removeItem('sn96_tut'); startFromMenu(false)"); await pg.wait_for_timeout(2600)
        print('tut', await pg.evaluate("[TUT.on, TUT.step]")); await pg.screenshot(path='out/pg_tut0.png')
        await pg.keyboard.down('ArrowLeft'); await pg.wait_for_timeout(1500); await pg.keyboard.up('ArrowLeft')
        print('tut after steer', await pg.evaluate("[TUT.on, TUT.step]"))
        # jump to the flare step
        await pg.evaluate("TUT.step=4; TUT.t=0"); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/pg_tutflare.png')
        print('practice missile', await pg.evaluate("__G().missiles.length"))
        await pg.keyboard.press('KeyF'); await pg.wait_for_timeout(500); print('tut step', await pg.evaluate("TUT.step"))
        await pg.evaluate("tutEnd(true)")
        # clear a night -> results card + XP
        await pg.evaluate("(()=>{ S.left=0; nightClear(); })()"); await pg.wait_for_timeout(2200); await pg.screenshot(path='out/pg_results.png')
        print('prof', await pg.evaluate("[PROF.lvl, PROF.xp, PROF.nights, Object.keys(PROF.ach), TOASTS.length]"))
        await pg.wait_for_timeout(6000); print('mode after clear', await pg.evaluate("S.mode"))
        # daily
        await pg.evaluate("gameOver('X'); S.mode='title'; dailyStart(); startFromMenu(false)"); await pg.wait_for_timeout(2600)
        print('daily', await pg.evaluate("[S.daily && S.daily.key, R.name, S.daily && S.daily.mods.map(m=>m.id), P.maxhp, flareCap(), TUT.on]"))
        await pg.evaluate("(()=>{ S.left=0; nightClear(); })()"); await pg.wait_for_timeout(5200); print('after daily', await pg.evaluate("[S.mode, PROF.daily]"))
        print(errs[:5]); await b.close()
asyncio.run(main())
