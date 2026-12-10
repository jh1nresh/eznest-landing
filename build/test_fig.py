import asyncio, json
from playwright.async_api import async_playwright
U='file:///workspace/shared/design/2026-10-27-eznest-landing-design/prototype/nesting.html'
async def main():
    out={}
    async with async_playwright() as p:
        b=await p.chromium.launch()
        # 1 manual steps (no reduced motion)
        pg=await (await b.new_context(viewport={'width':1440,'height':800})).new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U+'?embed=1'); await pg.wait_for_timeout(300)
        st=lambda: pg.evaluate("[ezSt.t.toFixed(2), [...document.querySelectorAll('.act')].map(b=>b.disabled?0:1).join('')]")
        out['initial']=await st()
        await pg.click('text=1 Row layout'); await pg.wait_for_timeout(4500); out['after1']=await st()
        await pg.click('text=2 Nest'); await pg.wait_for_timeout(4300); out['after2']=await st()
        await pg.click('text=3 Cut lines'); await pg.wait_for_timeout(2200); out['after3']=await st()
        await pg.click('text=4 Hot folder'); await pg.wait_for_timeout(3800); out['after4']=await st()
        await pg.screenshot(path='../prototype/shots/t-manual-end.png')
        # play / pause
        await pg.click('text=Start over'); await pg.click('button:has-text("Play")'); await pg.wait_for_timeout(1500)
        out['playing']=await st(); out['playLabel']=await pg.evaluate("document.querySelector('.act').textContent")
        await pg.click('button:has-text("Pause")'); t1=await st(); await pg.wait_for_timeout(800); t2=await st(); out['paused_holds']= t1[0]==t2[0]
        # render cost
        out['render_ms']=await pg.evaluate("""()=>{const n=60;const a=performance.now();for(let i=0;i<n;i++){ezSt.t=1+i*0.2;ezUI.render()}return (performance.now()-a)/n}""")
        out['svg_bytes']=await pg.evaluate("document.getElementById('art').innerHTML.length")
        out['dom_nodes']=await pg.evaluate("document.getElementById('art').querySelectorAll('*').length")
        out['errs']=errs
        # throttled
        cdp=await pg.context.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        out['render_ms_4x']=await pg.evaluate("""()=>{const n=40;const a=performance.now();for(let i=0;i<n;i++){ezSt.t=1+i*0.3;ezUI.render()}return (performance.now()-a)/n}""")
        # real fps in autoplay under 4x
        await pg.goto(U+'?embed=1&autoplay=1'); 
        await pg.evaluate("window.__f=0;(()=>{const o=ezUI.render;ezUI.render=function(){window.__f++;return o.apply(this,arguments)}})()")
        await pg.wait_for_timeout(3000); out['fps_4x_cpu']=(await pg.evaluate("window.__f"))/3
        await cdp.send('Emulation.setCPUThrottlingRate',{'rate':1})
        await pg.goto(U+'?embed=1&autoplay=1'); await pg.evaluate("window.__f=0;(()=>{const o=ezUI.render;ezUI.render=function(){window.__f++;return o.apply(this,arguments)}})()")
        await pg.wait_for_timeout(3000); out['fps_1x']=(await pg.evaluate("window.__f"))/3
        out['file_kb']=round(__import__('os').path.getsize('../prototype/nesting.html')/1024,1)
        # 2 reduced motion
        ctx=await b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce'); pr=await ctx.new_page()
        await pr.goto(U+'?embed=1&autoplay=1'); await pr.wait_for_timeout(600)
        out['rm_autoplay_t']=await pr.evaluate("ezSt.t")
        await pr.click('text=1 Row layout'); await pr.wait_for_timeout(100); out['rm_after_step1_t']=await pr.evaluate("ezSt.t")
        await pr.click('text=2 Nest'); await pr.wait_for_timeout(100); out['rm_after_step2_t']=await pr.evaluate("ezSt.t")
        await pr.screenshot(path='../prototype/shots/t-rm-390.png')
        # hidden tab pause
        await b.close()
    print(json.dumps(out,indent=1))


if __name__ == '__main__':
    asyncio.run(main())
