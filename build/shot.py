import sys, asyncio, json
from playwright.async_api import async_playwright
# usage: shot.py url out.png width height [rm]
async def main(url, out, w, h, rm):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width':w,'height':h}, reduced_motion='reduce' if rm else 'no-preference')
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto(url); await pg.wait_for_timeout(700)
        await pg.screenshot(path=out)
        d = await pg.evaluate("document.documentElement.dataset.errors||''")
        print('errors:', errs, d)
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), len(sys.argv)>5))
