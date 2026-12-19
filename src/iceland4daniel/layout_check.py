"""Layout stability check: every fixed element must sit at exactly the same
place on every day and every tab, at several screen widths.
Usage: python3 layout_check.py http://localhost:8765/
"""
import asyncio, sys, json
from playwright.async_api import async_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
WIDTHS = [360, 390, 430, 600, 768, 1000, 1280, 1440]

JS = r"""() => {
  const r = e => { if(!e) return null; const b=e.getBoundingClientRect(); return [Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)] };
  const out = {};
  out.bar = r(document.querySelector('.bar'));
  out.h1 = r(document.querySelector('.masthead h1'));
  document.querySelectorAll('.chip').forEach((c,i)=>{ const s=c.parentNode; out['chip'+i] = [c.offsetLeft, c.offsetWidth, c.offsetHeight, getComputedStyle(s).display==='none'?0:1] });
  out.strip = r(document.querySelector('.strip'));
  document.querySelectorAll('.rail a').forEach((a,i)=>{ out['rail'+i] = r(a) });
  out.rail = r(document.querySelector('.rail'));
  const p = document.querySelector('.panel.on');
  out.main = r(document.querySelector('main')).slice(0,3);
  out.dayhead = r(p.querySelector('.dayhead'));
  out.num = r(p.querySelector('.num'));
  out.kick = r(p.querySelector('.kick')).slice(0,2);
  out.where = r(p.querySelector('.where')).slice(0,2);
  out.tabs = r(p.querySelector('.tabs'));
  p.querySelectorAll('.tb').forEach((t,i)=>{ out['tb'+i] = r(t) });
  const tp = p.querySelector('.tp:not([hidden])');
  out.content_top = r(tp.firstElementChild).slice(0,3);
  return out;
}"""

async def main():
    bad = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in WIDTHS:
            pg = await b.new_page(viewport={'width': w, 'height': 860})
            await pg.goto(URL); await pg.wait_for_timeout(500)
            ids = await pg.eval_on_selector_all('.panel', 'ps=>ps.map(p=>p.getAttribute("data-id"))')
            ref = None; refname = None
            for pid in ids:
                # navigate the way a person does: click the chip or the rail link
                sel = f'.rail a[data-t="{pid}"]' if w >= 1000 else f'.chip[data-t="{pid}"]'
                await pg.click(sel); await pg.wait_for_timeout(120)
                tabs = await pg.eval_on_selector_all(f'.panel[data-id="{pid}"] .tb', 'ts=>ts.map(t=>t.getAttribute("data-tab"))')
                for k in tabs:
                    await pg.click(f'.panel[data-id="{pid}"] .tb[data-tab="{k}"]'); await pg.wait_for_timeout(60)
                    m = await pg.evaluate(JS)
                    name = f'{pid}/{k}'
                    if ref is None:
                        ref, refname = m, name; continue
                    for key, v in m.items():
                        if key == 'content_top':
                            v = v[:2]; rv = ref[key][:2]
                        else:
                            rv = ref.get(key)
                        if v != rv:
                            bad.setdefault((w, key), []).append((name, v, refname, rv))
            await pg.close()
        await b.close()
    if not bad:
        print('OK: nothing moves'); return
    for (w, key), lst in sorted(bad.items()):
        print(f'width {w}: {key} moves in {len(lst)} views, e.g. {lst[0]}')

asyncio.run(main())
