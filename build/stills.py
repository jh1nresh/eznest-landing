import asyncio
from playwright.async_api import async_playwright
B='file:///workspace/shared/design/2026-10-27-eznest-landing-design/prototype/'
SETS={'nesting':[('1-parts',0.4),('2-rows',3.6),('3-nest',7.6),('4-cuts',9.4),('5-folder',13.6)],'output-handoff':[('1-idle',0.4),('2-job',2.5),('3-find',5.8),('4-made',8.9)]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,vw,sc in [('d',1100,1.5),('m',390,2)]:
            ctx=await b.new_context(viewport={'width':vw,'height':900},device_scale_factor=sc); pg=await ctx.new_page()
            for fig,lst in SETS.items():
                for tag,t in lst:
                    await pg.goto(f'{B}{fig}.html?embed=1&t={t}'); await pg.add_style_tag(content='.actions,.controls,.made-with{display:none!important}'); await pg.wait_for_timeout(250)
                    await (await pg.query_selector('.stage')).screenshot(path=f'../prototype/stills/{fig}-{tag}-{name}.png') if False else await pg.screenshot(path=f'../prototype/stills/{fig}-{tag}-{name}.png', clip=await pg.evaluate("(()=>{const r=document.querySelector('.stage').getBoundingClientRect(),c=document.getElementById('ezcap').getBoundingClientRect();return {x:Math.max(0,r.x),y:Math.max(0,r.y),width:Math.min(innerWidth,r.width),height:c.bottom-r.y+6}})()"))
        await b.close()
asyncio.run(main())
