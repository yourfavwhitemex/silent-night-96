import sys; sys.path.insert(0, 'tests')
# the player's own house: found from an exact fix, always on the list, bonus on delivery; exact spot never leaves the device
import asyncio, json, urllib.parse, re
from playwright.async_api import async_playwright
from osmnet import sub
J=json.loads(json.dumps(sub)); N=['East Avenue J-4','Sancroft Avenue','Beech Street','Cedar Court','Fern Avenue','Desert Willow Lane','West Avenue J-6','Raysack Drive','桜通り','Elm Street']
i=0
for e in J['elements']:
    if e['tags'].get('highway')=='residential': e['tags']['name']=N[i%len(N)]; i+=1
hs=[e for e in J['elements'] if e['tags'].get('building')=='house']; LAT0,LON0=34.6868,-118.1542
def cen(e): g=e['geometry'][:-1]; return sum(p['lat'] for p in g)/len(g),sum(p['lon'] for p in g)/len(g)
me=min((cen(e) for e in hs),key=lambda c:abs(c[0]-LAT0-.0004)+abs(c[1]-LON0-.0003)); GEO=(me[0]+.00003,me[1]-.00002)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); sent=[]
        for tag,vw in (('p',dict(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True)),('l',dict(viewport={'width':1280,'height':720}))):
            c=await b.new_context(geolocation={'latitude':GEO[0],'longitude':GEO[1],'accuracy':12},permissions=['geolocation'],**vw); pg=await c.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); await pg.add_init_script("localStorage.setItem('sn96_tut','1')")
            async def h(r):
                u=r.request.url
                if 'localhost' in u: return await r.continue_()
                body=urllib.parse.unquote(r.request.post_data or ''); sent.append(u+' '+body)
                if r.request.method!='POST': return await r.abort()
                a=re.search(r'\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',body); ok=a and abs((float(a[1])+float(a[3]))/2-LAT0)<.01
                await r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(J if ok else {'elements':[]}))
            await pg.route('**/*',h); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(5500); await pg.screenshot(path=f'out/mh_{tag}_title.png')
            print(tag,await pg.evaluate("({mine:!!MINE,signs:OSM_SIGNS.map(q=>q.n),at:OSM.data.at,ex:PICK.ex,off:MINE&&Math.round(Math.hypot(MINE.x-osmMe(OSM.data)[0],MINE.y-osmMe(OSM.data)[1])/3)+'m'})"))
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(900); await pg.keyboard.press('Space'); await pg.wait_for_timeout(900); await pg.evaluate("(()=>{P.inv=999;for(const e of enemies){e.cd=99}S.bossDue=-1;P.x=MINE.x+20;P.y=MINE.y+110;P.h=-Math.PI/2;cam={x:P.x,y:P.y,a:P.h};S.bannerT=0})()"); await pg.wait_for_timeout(250); await pg.screenshot(path=f'out/mh_{tag}_over.png')
            await pg.evaluate("(()=>{P.x=MINE.x+10;P.y=MINE.y+130;P.h=-Math.PI/2;cam={x:P.x,y:P.y,a:P.h};S.view='cockpit'})()"); await pg.wait_for_timeout(250); await pg.screenshot(path=f'out/mh_{tag}_ck.png')
            await pg.evaluate("(()=>{S.view='overhead';const n=houses.find(h=>h.target&&h!==MINE);window.__o=n;P.x=MINE.cx;P.y=MINE.cy+30;P.h=-Math.PI/2;P.dropCD=0;input.drop=true;window.__s=S.score})()"); await pg.wait_for_timeout(900); print('  target at start:',await pg.evaluate("MINE.done"),'score +',await pg.evaluate("S.score-__s"),'targets',await pg.evaluate("S.targets")); await pg.screenshot(path=f'out/mh_{tag}_drop.png'); await c.close()
        ex=('%.5f'%GEO[0],'%.5f'%-GEO[1]); print('exact spot sent out:',any(x in s for s in sent for x in ex),len(sent),'requests'); await b.close()
if __name__=='__main__': asyncio.run(main())
