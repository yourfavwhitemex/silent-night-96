import asyncio, sys, json
from playwright.async_api import async_playwright
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs=[]
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, has_touch=True); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/'+PAGE); await pg.wait_for_timeout(3600)
        await pg.evaluate("PICK.asked=true"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(1500)
        await pg.evaluate("(()=>{__G().P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
        await pg.evaluate("typeof PERF!==\"undefined\" && Object.defineProperty(PERF,\"slow\",{get(){return 0},set(){}})"); cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.evaluate("window.__ft=[]; (function f(t){ if(window.__lt) __ft.push(t-__lt); __lt=t; requestAnimationFrame(f); })(performance.now())")
        for i in range(4):
            await pg.keyboard.down('ArrowLeft'); await pg.wait_for_timeout(1500); await pg.keyboard.up('ArrowLeft')
            await pg.keyboard.down('ArrowRight'); await pg.wait_for_timeout(1000); await pg.keyboard.up('ArrowRight')
        r = await pg.evaluate("(()=>{const a=__ft.slice(5).sort((x,y)=>x-y); const n=a.length, avg=a.reduce((s,v)=>s+v,0)/n; let px=0; for(const v of BAKE.values()){px+=v.c.width*v.c.height+(v.e?v.e.width*v.e.height:0);} return {frames:n, avg:+avg.toFixed(1), p95:+a[Math.floor(n*0.95)].toFixed(1), max:+a[n-1].toFixed(1), bakes:BAKE.size, bakeMB:+(px*4/1e6).toFixed(0), HD: typeof HD!=='undefined'?HD:1}})()")
        print(PAGE, json.dumps(r), errs[:3]); await b.close()
asyncio.run(main())
