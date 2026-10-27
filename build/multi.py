import asyncio, sys
from playwright.async_api import async_playwright
# multi.py width height scale outprefix t1 t2 ... ; element screenshot of stage
async def main():
    w,h,sc,pre=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; ts=sys.argv[5:]
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=sc); pg=await ctx.new_page()
        pg.on('pageerror', lambda e: print('PAGEERR',e))
        for t in ts:
            await pg.goto('file:///workspace/shared/design/2026-10-27-eznest-landing-design/prototype/nesting.html?t='+t); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{pre}-t{t}.png')
            print(t, await pg.evaluate("document.documentElement.dataset.errors||''"), (await pg.evaluate("document.getElementById('art').innerHTML.includes('NaN')")))
        await b.close()
asyncio.run(main())
