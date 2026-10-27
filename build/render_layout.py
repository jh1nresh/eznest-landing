import asyncio, sys
from playwright.async_api import async_playwright
U='file:///workspace/shared/design/2026-10-27-eznest-landing-design/layout/index.html'
SEC=['.hero','#how','#nesting','#setup','#output','#faq','#join']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,w,h,sc in [('1440',1440,900,1),('390',390,844,2)]:
            ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=sc); pg=await ctx.new_page(); errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
            await pg.goto(U); await pg.wait_for_timeout(300)
            for y in range(0,9000,600):
                await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(60)
            await pg.evaluate('window.scrollTo(0,0)')
            # freeze live iframes on a representative frame for the render
            await pg.evaluate("""()=>{const f=document.querySelectorAll('iframe');const t=['9.4','5.8'];f.forEach((x,i)=>{x.loading='eager';x.src=x.src.replace('&autoplay=1','&t='+t[i])})}""")
            await pg.wait_for_timeout(1500)
            H=await pg.evaluate('document.documentElement.scrollHeight'); await pg.set_viewport_size({'width':w,'height':H}); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'../layout/landing-{name}-full.png')
            await pg.set_viewport_size({'width':w,'height':h}); await pg.wait_for_timeout(500)
            for s in SEC:
                el=await pg.query_selector(s)
                await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(200)
                await el.screenshot(path=f'../layout/section-{name}-{s.strip(".#")}.png')
            m=await pg.evaluate("({sw:document.documentElement.scrollWidth,iw:innerWidth,small:[...document.querySelectorAll('a.ez-btn,summary,a.l')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.textContent.trim().slice(0,20)),h:document.documentElement.scrollHeight})")
            print(name,m,errs)
        await b.close()
asyncio.run(main())
