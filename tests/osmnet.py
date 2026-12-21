# drives the real download path against a fake Overpass: refusals, open desert, streets with no buildings, dead servers
import asyncio, json, urllib.parse, re, sys
from playwright.async_api import async_playwright
sub=json.load(open('tests/data/test_osm_suburb.json')); LAT0,LON0=34.6868,-118.1542
def moved(j,la,lo,nob=False):
    j=json.loads(json.dumps(j)); dla,dlo=la-LAT0,lo-LON0
    for e in j['elements']:
        for g in e.get('geometry') or []: g['lat']+=dla; g['lon']+=dlo
        if 'lat' in e: e['lat']+=dla; e['lon']+=dlo
    if nob: j['elements']=[e for e in j['elements'] if 'building' not in e.get('tags',{})]
    return j
async def run(b,name,la,lo,mode):
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2); pg=await ctx.new_page(); errs=[]; log=[]
    await pg.add_init_script("localStorage.setItem('sn96_tut','1');localStorage.setItem('sn96_town',JSON.stringify({gps:true,lat:%f,lon:%f,city:'TESTVILLE',t:Date.now()}))"%(la,lo))
    pg.on('pageerror',lambda e:errs.append(str(e)))
    async def h(r):
        u=r.request.url
        if 'localhost' in u: return await r.continue_()
        if r.request.method!='POST': return await r.abort()
        q=urllib.parse.unquote(r.request.post_data[5:]); J=lambda o: r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(o))
        if mode=='dead': log.append('504'); return await r.fulfill(status=504,body='busy')
        if mode=='remark' and 'overpass-api.de' in u: log.append('remark'); return await J({'elements':[],'remark':'runtime error: Query timed out in "query" at line 1'})
        if 'around:' in q:
            log.append('around'); return await J({'elements':[{'type':'way','id':i,'center':{'lat':la+0.018+(i%4)*.0007,'lon':lo+0.004+(i//4)*.0007}} for i in range(16)]})
        s,w,n,e=map(float,re.search(r'\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',q).groups()); cla,clo=(s+n)/2,(w+e)/2
        home=abs(cla-la)<.0005 and abs(clo-lo)<.0005; log.append('box home' if home else 'box %.3f,%.3f'%(cla,clo))
        if not home and abs(cla-la)>1: return await J({'elements':[]})
        if mode=='open' and home: return await J({'elements':[]})
        return await J(moved(sub,cla,clo,mode=='nobldg'))
    await pg.route('**/*',h)
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(7000)
    st=await pg.evaluate("({on:OSM.on,state:OSM.state,err:OSM.err,houses:houses.length,kinds:new Set(houses.map(h=>h.kind)).size,cached:Object.keys(localStorage).filter(k=>k.startsWith('sn96_osm_')).length})")
    print(name,st,log[:5],errs[:2]); await pg.screenshot(path=f'out/net_{name}.png')
    if st['on']:
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(2600); await pg.evaluate("(()=>{__G().P.inv=999;for(const e of __G().enemies)e.cd=99;__S.bossDue=-1})()"); await pg.wait_for_timeout(1200); await pg.screenshot(path=f'out/net_{name}_play.png')
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for m in ['good','remark','open','nobldg','dead']: await run(b,m,34.65,-118.15,m)
        await b.close()
if __name__=="__main__": asyncio.run(main())
