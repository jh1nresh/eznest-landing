import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':800})
        pg.on('pageerror', lambda e: print('PAGEERR',e)); pg.on('console', lambda m: print('CON',m.type,m.text))
        await pg.goto('file:///workspace/shared/design/2026-10-27-eznest-landing-design/prototype/nesting.html?t=9'); await pg.wait_for_timeout(500)
        print(await pg.evaluate("[document.getElementById('pals')&&1, document.getElementById('fig').getAttribute('viewBox'), getComputedStyle(document.body).fontFamily, getComputedStyle(document.body).backgroundColor]"))
        await b.close()
asyncio.run(main())
