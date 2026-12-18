import asyncio, json, sys
from playwright.async_api import async_playwright
CASES = [('suburb', 34.6868, -118.1542, 'DESERT'), ('monaco', 43.7395, 7.4255, 'AUTO'), ('oakland', 37.8108, -122.3025, 'AUTO')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for name, lat, lon, look in CASES:
            ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(name + ': ' + str(e)))
            await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
            data = json.load(open(f'tests/data/test_osm_{name}.json'))
            info = await pg.evaluate("([j,lat,lon,look]) => { PICK.asked=true; PICK.look=look; const r = __osmInject(j, lat, lon); setHomeCoords(lat, lon, 'TEST'); return r; }", [data, lat, lon, look])
            t0 = await pg.evaluate("performance.now()")
            await pg.evaluate("buildWorld(HOME)"); t1 = await pg.evaluate("performance.now()")
            st = await pg.evaluate("({osm: OSM.on, houses: houses.length, statics: statics.length, cars: cars.length, roads: OSM_ROADS.length})")
            print(name, info, st, 'build ms', round(t1 - t0))
            gc = await pg.evaluate("(()=>{ const c=document.createElement('canvas'); c.width=c.height=768; const g=c.getContext('2d'); g.imageSmoothingEnabled=false; g.drawImage(ground,0,0,768,768); return c.toDataURL(); })()")
            import base64; open(f'out/osm_{name}_ground.png', 'wb').write(base64.b64decode(gc.split(',')[1]))
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(2600)
            await pg.evaluate("(()=>{__G().P.inv=999; for(const e of __G().enemies) e.cd=99; __S.bossDue=-1;})()")
            await pg.wait_for_timeout(1500); await pg.screenshot(path=f'out/osm_{name}_play.png')
            print('  play', await pg.evaluate("({mode: __S.mode, targets: __S.targets, tanks: __G().enemies.filter(e=>e.kind==='tank').length, pathTanks: __G().enemies.filter(e=>e.path).length})"))
            await ctx.close()
        print(errs[:5]); await b.close()
asyncio.run(main())
