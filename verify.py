#!/usr/bin/env python3
"""Verify every page at 1440 & 390: HTTP status, broken images, console errors, horizontal overflow.
usage: python3 verify.py BASE_URL [--shots]"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
SHOTS = '--shots' in sys.argv
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'verify')
pages = []
for dp, dn, fn in os.walk(os.path.join(ROOT, 'prod')):
    if 'index.html' in fn:
        rel = os.path.relpath(dp, os.path.join(ROOT, 'prod'))
        rel = '' if rel == '.' else rel + '/'
        if 'http-equiv="refresh"' not in open(os.path.join(dp, 'index.html')).read(): pages.append(rel)
pages.sort()
SHOT_PAGES = ['', 'weddings/', 'venues/', 'contact-us/', 'faq/', 'photos/', 'the-magnos/', 'blog/', 'inclusions/', 'about/']
async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        for vw, vh, tag in ((1440, 900, 'desktop'), (390, 844, 'mobile')):
            ctx = await b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=1, is_mobile=(tag=='mobile'), has_touch=(tag=='mobile'))
            for path in pages:
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m, errs=errs: errs.append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e, errs=errs: errs.append('PAGEERROR ' + str(e)))
                r = await pg.goto(BASE + path, wait_until='load', timeout=60000)
                await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,60));}window.scrollTo(0,0)}")
                await pg.wait_for_timeout(2500 if path in ('', 'contact-us/') else 600)
                broken = await pg.evaluate("()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getAttribute('src')&&!i.src.includes('honeybook.com/p.png')).map(i=>i.currentSrc||i.src)")
                ov = await pg.evaluate("()=>document.documentElement.scrollWidth-window.innerWidth")
                hb = await pg.evaluate("()=>{const w=document.querySelector('[class^=hb-p-]');return w?{iframes:w.querySelectorAll('iframe').length,h:w.getBoundingClientRect().height}:null}")
                res[f'{tag}:{path}'] = {'status': r.status, 'broken': broken, 'console': errs, 'overflow': ov, 'hb': hb}
                if SHOTS and path in SHOT_PAGES:
                    name = (path.strip('/') or 'home').replace('/', '_')
                    await pg.screenshot(path=f'{OUT}/{tag}_{vw}_{name}.png', full_page=(path in ('', 'weddings/', 'contact-us/')))
                await pg.close()
            await ctx.close()
        await b.close()
    bad = {k: v for k, v in res.items() if v['status'] != 200 or v['broken'] or v['console'] or v['overflow'] > 0}
    json.dump(res, open(f'{OUT}/results.json', 'w'), indent=1)
    print(f'checked {len(res)} page-views ({len(pages)} pages x 2 widths); problems: {len(bad)}')
    for k, v in bad.items(): print(k, json.dumps(v)[:600])
    for k, v in res.items():
        if v['hb']: print('HB', k, v['hb'])
asyncio.run(main())
