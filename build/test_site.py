#!/usr/bin/env python3
"""Check the built preview over HTTP. Requires playwright; no external requests."""
import argparse
import asyncio
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        for key in ('src', 'href', 'data-src'):
            if attrs.get(key):
                self.links.append(attrs[key])
        if 'srcset' in attrs:
            self.links.extend(item.strip().split()[0] for item in attrs['srcset'].split(','))


def check_files():
    assert (DIST / 'index.html').exists(), 'Run python3 build/build_site.py first'
    for page in DIST.rglob('*.html'):
        parser = References()
        parser.feed(page.read_text())
        for link in parser.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = ((DIST / unquote(url.path).lstrip('/')) if url.path.startswith('/')
                      else (page.parent / unquote(url.path))).resolve() if url.path else page
            assert target.is_relative_to(DIST), link
            assert target.is_file(), f'{page.name}: missing {link}'
            if url.fragment:
                dest = References()
                dest.feed(target.read_text())
                assert url.fragment in dest.ids, f'{page.name}: missing anchor {link}'
    for css in DIST.rglob('*.css'):
        for link in re.findall(r'url\(["\']?([^\)"\']+)', css.read_text()):
            if not urlsplit(link).scheme:
                assert (css.parent / link).is_file(), f'{css}: {link}'
    page = (DIST / 'index.html').read_text()
    for forbidden in ('Claim slot', 'maker line', 'gated', 'href="#"', 'Placeholder', '<form', '<input'):
        assert forbidden not in page, forbidden
    assert 'noindex' not in page
    assert not list(DIST.rglob('*.py'))
    assert all(p.is_relative_to(DIST / 'prototype/output-art') for p in DIST.rglob('*.png'))
    assert (DIST / 'tokens/assets/OFL.txt').stat().st_size > 4000


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


async def check_browser(base, channel, screenshots):
    from playwright.async_api import async_playwright
    errors, external, failed = [], [], []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            channel=channel, args=['--eznest-landing-qa'])
        try:
            async def new_page(**options):
                context = await browser.new_context(**options)
                async def route_request(route):
                    if route.request.url == base + 'api/community-count':
                        # Fixed synthetic aggregate; never call production from UI tests.
                        await route.fulfill(status=200, content_type='application/json', body='{"completedNests":1234}')
                    elif not route.request.url.startswith(base):
                        external.append(route.request.url)
                        await route.abort()
                    else:
                        await route.continue_()
                await context.route('**/*', route_request)
                page = await context.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.on('response', lambda response: failed.append(response.url) if response.status >= 400 else None)
                return page

            for width in (1440, 1024, 768, 390, 320):
                page = await new_page(viewport={'width': width, 'height': 900})
                await page.goto(base)
                await page.locator('[data-community-count]').wait_for(state='visible')
                assert await page.locator('[data-community-total]').inner_text() == '1,234'
                invite = page.locator('#output .output-cta a')
                assert await invite.is_visible()
                assert await invite.get_attribute('href') == 'https://output.jeezlabs.io/waitlist?from=eznest-site'
                assert await invite.evaluate('''a => {
                    const button = a.getBoundingClientRect();
                    const demo = document.querySelector('.output-walkthrough').getBoundingClientRect();
                    const copy = document.querySelector('.output-cta p').getBoundingClientRect();
                    return button.right <= innerWidth && button.left >= 0 && button.top >= demo.bottom
                        && (innerWidth <= 620 ? button.top >= copy.bottom : button.left >= copy.right);
                }'''), width
                await page.keyboard.press('Tab')
                assert await page.locator('.skip-link').evaluate('(e)=>e === document.activeElement')
                await page.keyboard.press('Enter')
                assert await page.locator('#top').evaluate('(e)=>e === document.activeElement')
                # A native dialog keeps platform instructions prominent and accessible.
                dialog = page.locator('#download-dialog')
                trigger = page.locator('.download-trigger')
                assert not await dialog.is_visible()
                await trigger.click()
                assert await dialog.is_visible()
                assert await dialog.get_by_role('link', name='Download for Windows').is_visible()
                assert await dialog.get_by_role('link', name='Download for Mac').is_visible()
                sample = dialog.locator('a[download]')
                assert await sample.is_visible()
                async with page.expect_download() as first_nest:
                    await sample.click()
                download = await first_nest.value
                assert download.suggested_filename == 'eznest-first-nest.pdf'
                assert (await download.path()).read_bytes() == (DIST / download.suggested_filename).read_bytes()
                assert await dialog.evaluate('(e)=>e.scrollWidth <= e.clientWidth'), width
                await page.keyboard.press('Escape')
                assert not await dialog.is_visible()
                assert await trigger.evaluate('(e)=>e === document.activeElement')
                await trigger.click()
                await dialog.get_by_role('button', name='Close download window').click()
                assert not await dialog.is_visible()
                for element in await page.locator('iframe').all():
                    await element.scroll_into_view_if_needed()
                    frame = await (await element.element_handle()).content_frame()
                    await frame.wait_for_selector('#fig')
                    if await element.evaluate('e => Boolean(e.closest("#nesting"))'):
                        assert await frame.evaluate('''() => [document.documentElement, document.body]
                          .every(e => getComputedStyle(e).backgroundColor === 'rgba(0, 0, 0, 0)')'''), 'Opaque hero animation background'
                    if 'output-network' in await element.get_attribute('data-src'):
                        assert await frame.locator('.fleetStage').is_visible()
                        assert await frame.locator('.fleetMachine').count() >= 2
                        send = frame.get_by_role('button', name=re.compile('Send work out'))
                        earn = frame.get_by_role('button', name=re.compile('Bring work in'))
                        assert await send.get_attribute('aria-pressed') == 'true'
                        assert await frame.locator('.order h3').inner_text() == '200 stickers due tomorrow'
                        assert await frame.locator('.order p').inner_text() == 'Your next opening is in two days.'
                        assert await frame.locator('.handoff p').all_inner_texts() == [
                            'You take the order and share the job details.',
                            'Finds a shop that can print today.',
                            'Prints all 200. You keep the customer.',
                        ]
                        assert await frame.locator('.transfer svg').count() == 2
                        assert await frame.locator('.machineCaption, .machineName, .contextBubble').count() == 0
                        await earn.click()
                        assert await frame.locator('.order h3').inner_text() == '300 stickers due tomorrow'
                        assert await frame.locator('.order p').inner_text() == 'Another shop needs a printer today.'
                        assert await frame.locator('.handoff p').last.inner_text() == 'You print the stickers and get paid.'
                        assert await earn.get_attribute('aria-pressed') == 'true'
                        assert await frame.locator('.currentExample').inner_text() == 'Your spare capacity'
                        assert await frame.locator('.shop h4').last.inner_text() == 'Your shop'
                        await send.press('Enter')
                        assert await frame.locator('.shop h4').first.inner_text() == 'Your shop'
                        await frame.get_by_role('button', name='Next example').click()
                        assert await frame.locator('.currentExample').inner_text() == 'Your spare capacity'
                        assert await earn.get_attribute('aria-pressed') == 'true'
                        await frame.get_by_role('button', name='Previous example').click()
                        assert await send.get_attribute('aria-pressed') == 'true'
                        assert await frame.locator('.currentExample').inner_text() == 'A rush order'
                    await page.wait_for_timeout(250)
                    assert await element.evaluate('f => f.closest(".live").nextElementSibling.hidden'), 'Duplicate stills beside animation'
                    assert await element.evaluate('''f => {
                        const buttons = [...f.contentDocument.querySelectorAll('.act')]
                          .filter(b => b.getBoundingClientRect().height > 0);
                        return buttons.length === 0;
                    }'''), f'Landing controls should be absent at {width}'
                    assert await element.evaluate('f => f.contentDocument.documentElement.scrollWidth <= f.clientWidth'), width
                assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                if width < 800:
                    await page.locator('.nav summary').click()
                    await page.keyboard.press('Escape')
                    assert not await page.locator('.nav details').evaluate('(e)=>e.open')
                    await page.locator('.nav summary').click()
                    await page.locator('.nav details a[href="about.html"]').click()
                    await page.wait_for_url('**/about.html')
                    await page.go_back()
                    assert not await page.locator('.nav details').evaluate('(e)=>e.open')
                assert await page.locator('#setup').is_visible()
                await page.locator('.q summary').first.click()
                assert await page.locator('.q').first.evaluate('(e)=>e.open')
                if screenshots and width in (1440, 390):
                    for frame in page.frames[1:]:
                        await frame.evaluate('typeof window.seek === "function" && window.seek(8.8)')
                    await page.evaluate('scrollTo(0,0)')
                    await page.wait_for_timeout(300)
                    await page.screenshot(path=str(screenshots / f'landing-{width}.png'), full_page=True)
                await page.context.close()

            # Information pages use the existing privacy-page layout at both sizes.
            for width in (1440, 390):
                for name in ('about', 'contact', 'privacy', '404'):
                    page = await new_page(viewport={'width': width, 'height': 844})
                    await page.goto(f'{base}{name}.html')
                    assert await page.locator('h1').count() == 1
                    assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (name, width)
                    if screenshots:
                        await page.screenshot(path=str(screenshots / f'{name}-{width}.png'), full_page=True)
                    await page.context.close()

            # Both fallback modes include all scenes and never load an animation.
            for options in ({'reduced_motion': 'reduce'}, {'java_script_enabled': False}):
                page = await new_page(viewport={'width': 390, 'height': 844}, **options)
                await page.goto(base)
                assert await page.locator('.stills:visible').count() == 2
                assert await page.locator('iframe[src]').count() == 0
                assert await page.locator('#nesting .stills figure').count() == 5
                if options.get('java_script_enabled') is False:
                    await page.locator('.download-picker > summary').click()
                else:
                    await page.locator('.download-trigger').click()
                assert await page.get_by_role('link', name='Download for Windows').is_visible()
                assert await page.get_by_role('link', name='Download for Mac').is_visible()
                if options.get('java_script_enabled') is not False:
                    await page.keyboard.press('Escape')
                assert await page.locator('#setup').is_visible()
                await page.locator('.q summary').first.click()
                assert await page.locator('.q').first.get_attribute('open') is not None
                await page.context.close()

            page = await new_page(viewport={'width': 390, 'height': 844})
            await page.goto(base)
            await page.locator('#nesting iframe').scroll_into_view_if_needed()
            frame = await (await page.locator('#nesting iframe').element_handle()).content_frame()
            await frame.wait_for_selector('#fig')
            await page.emulate_media(reduced_motion='reduce')
            await page.wait_for_timeout(100)
            assert await page.locator('iframe[src]').count() == 0
            assert await page.locator('.stills:visible').count() == 2
            await page.emulate_media(reduced_motion='no-preference')
            await page.locator('#nesting iframe').scroll_into_view_if_needed()
            frame = await (await page.locator('#nesting iframe').element_handle()).content_frame()
            await frame.wait_for_selector('#fig')
            await page.locator('.foot a[href="privacy.html"]').click()
            assert await page.locator('h1').inner_text() == 'Privacy, plainly.'
            await page.context.close()

            # Local HTML previews use opaque file origins, so readiness must not
            # depend on parent access to the child document (regression coverage).
            for entry in (ROOT / 'layout/index.html', DIST / 'index.html'):
                context = await browser.new_context(viewport={'width': 390, 'height': 844})
                page = await context.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                await page.goto(entry.as_uri())
                for element in await page.locator('iframe').all():
                    await element.scroll_into_view_if_needed()
                    await page.wait_for_function('''() => [...document.querySelectorAll('iframe')]
                      .filter(f => f.getBoundingClientRect().top < innerHeight && f.getBoundingClientRect().bottom > 0)
                      .every(f => f.closest('.live').nextElementSibling.hidden)''')
                    assert await element.evaluate('f => f.closest(".live").nextElementSibling.hidden')
                    frame = await (await element.element_handle()).content_frame()
                    assert await frame.evaluate('''() => [...document.querySelectorAll('.act')]
                      .every(b => b.getBoundingClientRect().bottom <= innerHeight)''')
                if screenshots and entry.parent.name == 'layout':
                    await page.locator('#nesting').screenshot(path=str(screenshots / 'local-nesting-390.png'))
                await page.emulate_media(reduced_motion='reduce')
                await page.wait_for_timeout(100)
                assert await page.locator('.stills:visible').count() == 2
                assert await page.locator('iframe[src]').count() == 0
                await context.close()

            # Copy uses the displayed, public setup instructions; denial leaves them selectable.
            page = await new_page(permissions=['clipboard-read', 'clipboard-write'])
            await page.goto(base)
            expected_prompt = (await page.locator('#setup-prompt').text_content()).strip()
            await page.locator('#ai-setup > summary').click()
            await page.get_by_role('button', name='Copy setup prompt').click()
            await page.wait_for_function("document.getElementById('copy-status').textContent.startsWith('Copied.')")
            assert (await page.evaluate('navigator.clipboard.readText()')).replace('\r\n', '\n') == expected_prompt
            await page.locator('.download-trigger').click()
            await page.get_by_role('button', name='Copy instructions for your AI').click()
            await page.wait_for_function("document.getElementById('dialog-copy-status').textContent.startsWith('Copied.')")
            assert (await page.evaluate('navigator.clipboard.readText()')).replace('\r\n', '\n') == expected_prompt
            guide_response = await page.request.get(base.rstrip('/') + '/setup.txt')
            assert guide_response.status == 200
            assert (await guide_response.text()).replace('\r\n', '\n').strip() == expected_prompt
            await page.context.close()

            page = await new_page()
            await page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value: {writeText: async () => {throw new Error('denied')}}})")
            await page.goto(base)
            await page.locator('#ai-setup > summary').click()
            await page.get_by_role('button', name='Copy setup prompt').click()
            await page.wait_for_function("document.querySelector('.prompt-details').open")
            assert 'Select and copy' in await page.locator('#copy-status').inner_text()
            await page.locator('.download-trigger').click()
            await page.get_by_role('button', name='Copy instructions for your AI').click()
            assert 'Select and copy' in await page.locator('#dialog-copy-status').inner_text()
            assert await page.locator('#download-dialog').is_visible()
            assert await page.get_by_role('textbox', name='Setup instructions').input_value() == (await page.locator('#setup-prompt').text_content()).strip()
            await page.context.close()

            # Continuous hero loops and the OUTPUT story both remain pausable.
            page = await new_page(viewport={'width': 1440, 'height': 900})
            await page.goto(base)
            for element in await page.locator('iframe').all():
                await element.scroll_into_view_if_needed()
                frame = await (await element.element_handle()).content_frame()
                if 'nesting' in await element.get_attribute('data-src'):
                    await frame.wait_for_function('ezSt.loops >= 2 && ezSt.auto', timeout=12500)
                    motion = frame.get_by_role('button', name='Pause animation', exact=True)
                    await motion.focus()
                    await page.keyboard.press('Enter')
                    paused = await frame.evaluate('ezSt.t')
                    await page.wait_for_timeout(250)
                    assert await frame.evaluate('ezSt.t') == paused
                    await page.keyboard.press('Enter')
                    assert await frame.evaluate('ezSt.auto')
                else:
                    await frame.locator('[data-role-example="outgoing"]').click()
                    assert await frame.locator('.schedule').all_inner_texts() == ['Fully booked', '1 slot open']
                    assert await frame.locator('.shop').first.locator('[data-work="busy"]').count() == 3
                    roller = await frame.locator('[data-work="busy"] .machineArt').first.element_handle()
                    await frame.wait_for_function('document.querySelector(".scene").dataset.phase === "1"', timeout=7500)
                    assert await roller.evaluate('(e) => e.isConnected')
                    motion = frame.get_by_role('button', name='Pause animation', exact=True)
                    await motion.focus()
                    await page.keyboard.press('Enter')
                    assert await frame.locator('#fig').get_attribute('data-running') == 'false'
                    await page.keyboard.press('Enter')
                    assert await frame.locator('#fig').get_attribute('data-running') == 'true'
                    await frame.locator('.schedule[data-state="printing"]').wait_for(state='visible', timeout=9000)
                    assert await frame.locator('.schedule').last.inner_text() == 'Printing 200'
                    assert await frame.locator('[data-work="printing"]').count() == 1
                    await frame.locator('.schedule[data-state="done"]').wait_for(state='visible', timeout=6000)
                    assert await frame.locator('.schedule').last.inner_text() == '200 printed'
                    assert await frame.locator('[data-work="done"]').count() == 1
                    for label in ('Your spare capacity', 'A bigger job', 'A distant delivery', 'A smaller run', 'A merch order', 'A rush order'):
                        await frame.get_by_role('button', name='Next example').click()
                        assert await frame.locator('.currentExample').inner_text() == label
                        if label not in ('Your spare capacity', 'A rush order'):
                            assert await frame.locator('[data-work="busy"]').count() == 0
                            assert await frame.locator('.schedule').count() == 0
                        else:
                            assert await frame.locator('.schedule').all_inner_texts() == ['Fully booked', '1 slot open']
                        assert await frame.locator('.position i[data-current]').count() == 1
                        assert await frame.locator('.order p').is_visible()
                        assert await frame.locator('.handoff p:visible').count() == 3
                        assert await frame.locator('.fleetStage [data-active=true]').count() == 1
                        assert await frame.locator('.scene').evaluate('(e) => e.scrollWidth <= e.clientWidth')
                assert await frame.locator('.act:visible').count() == 0
            await page.context.close()

            # Exercise real clocks, interruption, manual steps and a stale replay timer.
            for name in ('nesting', 'output-handoff'):
                page = await new_page(viewport={'width': 390, 'height': 844})
                await page.goto(f'{base}prototype/{name}.html?embed=1')
                play = page.locator('[data-role="play"]')
                await play.click()
                await page.wait_for_timeout(500)
                assert await page.evaluate('ezSt.t') > 0
                await play.click()
                paused = await page.evaluate('ezSt.t')
                await page.wait_for_timeout(200)
                assert await page.evaluate('ezSt.t') == paused
                await page.get_by_role('button', name='Start over', exact=True).click()
                await page.locator('.act').nth(1).click()
                assert await play.inner_text() == 'Pause'
                await play.click()
                assert not await page.evaluate('ezSt.running')
                await page.evaluate('seek(EZ_TOTAL - 0.05)')
                await play.click()
                await page.wait_for_function('ezSt.loops === 1')
                await play.click()  # Cancel during the loop-end delay.
                await play.click()  # A fresh run must survive the old timer.
                await page.wait_for_timeout(1550)
                assert await page.evaluate('ezSt.t') > 1.2, 'Stale timer restarted playback'
                await page.get_by_role('button', name='Start over', exact=True).click()
                assert await page.evaluate('ezSt.t') == 0
                # Reduced motion advances each step immediately, including the final step.
                await page.emulate_media(reduced_motion='reduce')
                await page.reload()
                count = await page.locator('.act').count()
                for i in range(1, count - 1):
                    await page.locator('.act').nth(i).click()
                assert await page.evaluate('ezSt.t === EZ_TOTAL')
                await page.context.close()
        finally:
            await browser.close()
    assert not errors, errors
    assert not failed, failed
    assert not external, external
    return {'viewports': [1440, 1024, 768, 390, 320], 'page_errors': errors,
            'failed_requests': failed, 'external_requests': external,
            'fallbacks': ['reduced motion', 'no JavaScript', 'live motion preference change'],
            'interactions': ['keyboard', 'menu', 'FAQ', 'privacy', 'play/pause', 'manual steps', 'reset', 'replay interruption']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--channel', default=None, help='Use chrome for an installed Google Chrome')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    check_files()
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(DIST)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        result = asyncio.run(check_browser(f'http://127.0.0.1:{server.server_port}/', args.channel, args.screenshots))
        print(json.dumps({'result': 'PASS', **result}, indent=2))
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == '__main__':
    main()

