import asyncio, json, base64
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if 'localhost' not in r.request.url else r.continue_())
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600)
        data = json.load(open('tests/data/test_osm_monaco_port.json'))
        for regi in [2, 1, 3]:   # AUSTRALIA (opera by the water), ASIA (pagoda), EUROPE (market + cathedral)
            info = await pg.evaluate("([j, i]) => { const r = REGIONS[i], [la, lo] = osmSpot(r); const res = __osmInject(j, 43.7335, 7.4210, la, lo); buildWorld(r); bakeClear(); const lm = statics.filter(o => ['opera','pagoda','torii','xmas_tree','cathedral','stall_a'].includes(o.kind)).map(o => o.kind); let w = 0; for (let k = 0; k < OSMW.length; k += 97) if (OSMW[k] === 8) w++; return [r.name, res, OSM.on, houses.length, lm, Math.round(w / (OSMW.length / 97) * 100) + '% water']; }", [data, regi])
            print(info)
            gc = await pg.evaluate("(()=>{ const c=document.createElement('canvas'); c.width=c.height=768; const g=c.getContext('2d'); g.imageSmoothingEnabled=false; g.drawImage(ground,0,0,768,768); return c.toDataURL(); })()")
            open(f'out/reg_{regi}.png', 'wb').write(base64.b64decode(gc.split(',')[1]))
        # fly the Australia stop
        await pg.evaluate("([j]) => { const r = REGIONS[2]; PICK.asked = true; }", [data])
        print(errs[:3]); await b.close()
asyncio.run(main())
