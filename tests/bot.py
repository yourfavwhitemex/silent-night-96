import asyncio
from playwright.async_api import async_playwright
JS = """(()=>{const g=__G(),P=g.P;const t=g.houses.filter(h=>h.target).sort((a,b)=>Math.hypot(a.cx-P.x,a.cy-P.y)-Math.hypot(b.cx-P.x,b.cy-P.y))[0];
if(!t)return{turn:0,drop:false,m:__S.mode,hp:P.hp,sc:__S.score,n:__S.night};const T=0.62,lx=P.x+P.vx*.55*T,ly=P.y+P.vy*.55*T;
const want=Math.atan2(t.cy-ly,t.cx-lx);let d=(want-P.h)%(2*Math.PI);if(d>Math.PI)d-=2*Math.PI;if(d<-Math.PI)d+=2*Math.PI;
const dd=Math.hypot(t.cx-lx,t.cy-ly);return{turn:Math.abs(d)<0.08?0:Math.sign(d),drop:!!dropAim().best,hp:P.hp,sc:__S.score,m:__S.mode,mis:g.missiles.length,left:__S.left,n:__S.night}})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=3)
        errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERR '+str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3600); await pg.evaluate('PICK.asked=true')
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(500)
        held=None; shots=0
        for i in range(900):
            r = await pg.evaluate(JS)
            k = {1:'ArrowRight',-1:'ArrowLeft'}.get(r['turn'])
            if k!=held:
                if held: await pg.keyboard.up(held)
                if k: await pg.keyboard.down(k)
                held=k
            if r['drop']: await pg.keyboard.press('Space')
            if i%40==0: print(i, r)
            if r['drop'] and shots<2:
                await pg.screenshot(path=f'out/b_{shots}.png'); shots+=1
            if r['m']=='over': print('over', r); break
            await pg.wait_for_timeout(80)
        await pg.screenshot(path='out/b_end.png')
        print(errs[:10])
        await b.close()
asyncio.run(main())
