import asyncio
from playwright.async_api import async_playwright
U='file:///workspace/shared/design/2026-10-27-eznest-landing-design/prototype/output-handoff.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await (await b.new_context(viewport={'width':1440,'height':760})).new_page()
        pg.on('pageerror', lambda e: print('PAGEERR',e)); 
        for t in ['0.5','2','4.2','5.8','7','8.8']:
            await pg.goto(U+'?embed=1&t='+t); await pg.wait_for_timeout(250); await pg.screenshot(path=f'../prototype/shots/o-t{t}.png')
            print(t, await pg.evaluate("document.documentElement.dataset.errors||''"), await pg.evaluate("document.getElementById('art').innerHTML.includes('NaN')"))
        await b.close()
asyncio.run(main())
