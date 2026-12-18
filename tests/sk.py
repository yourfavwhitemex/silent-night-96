import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and 'Failed to load' not in m.text and errs.append(m.text))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        print('words', await pg.evaluate("Object.keys(SK.words).length"))
        await pg.evaluate("PICK.asked=true"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(2600)
        await pg.evaluate("(()=>{__G().P.inv=0; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
        # missiles with contrails
        await pg.evaluate("(()=>{const P=__G().P; for(let i=0;i<3;i++) __G().missiles.push({x:P.x-Math.cos(P.h+i*0.5-0.5)*150,y:P.y-Math.sin(P.h+i*0.5-0.5)*150,h:P.h,sp:90,alt:PA(),life:6,near:false});})()")
        await pg.wait_for_timeout(700); await pg.screenshot(path='out/sk_missiles.png')
        await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(250); await pg.screenshot(path='out/sk_loop.png')
        await pg.wait_for_timeout(1200)
        # delivery effects at a spot ahead
        await pg.evaluate("(()=>{const P=__G().P; const x=P.x+Math.cos(P.h)*60,y=P.y+Math.sin(P.h)*60; skNova(x,y,30,{r:22}); skKira(x+10,y,40); skWord('pon',x,y,52,{w:40,col:'#7dff9a',force:true}); })()")
        await pg.wait_for_timeout(150); await pg.screenshot(path='out/sk_deliver.png')
        await pg.wait_for_timeout(1000)
        await pg.evaluate("(()=>{const P=__G().P; spawnBoss(); const B=__S.boss; B.x=P.x+Math.cos(P.h)*70; B.y=P.y+Math.sin(P.h)*70; })()")
        await pg.wait_for_timeout(300); await pg.screenshot(path='out/sk_gogo.png')
        await pg.wait_for_timeout(1500)
        await pg.evaluate("(()=>{const B=__S.boss; bossHit(1,B.x,B.y,'DIRECT HIT!');})()")
        await pg.wait_for_timeout(160); await pg.screenshot(path='out/sk_hit.png')
        await pg.keyboard.down('KeyB'); await pg.wait_for_timeout(300); await pg.screenshot(path='out/sk_boost.png'); await pg.keyboard.up('KeyB')
        await pg.keyboard.press('KeyC'); await pg.wait_for_timeout(400); await pg.keyboard.press('KeyQ'); await pg.wait_for_timeout(200); await pg.screenshot(path='out/sk_ck.png')
        print(errs[:5]); await b.close()
asyncio.run(main())
