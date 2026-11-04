"""Check that form fields line up: for every group of sibling `label.f` boxes, inputs/selects in the same visual row must
share the same bottom edge and height (a wrapped two-line label must not push its input down).

Usage:  python align_check.py path/to/app.html ["[data-tab=cost]" "[data-tab=inputs]" ...]
Each extra argument is a CSS selector clicked in turn (tabs / sub-tabs); the current view is measured after every click.
The network is blocked on purpose (external CDN scripts are skipped), so the page must work without them.
Exit code 1 when any misaligned row is found. Target: 0."""
import sys
from playwright.sync_api import sync_playwright
JS="""()=>{ const groups=new Set([...document.querySelectorAll('label.f')].map(l=>l.parentElement)); const bad=[];
  groups.forEach((g,gi)=>{ const items=[...g.children].filter(l=>l.matches('label.f')).map(l=>{ const c=l.querySelector('input,select,textarea,div');
      const r=c?c.getBoundingClientRect():null; return {t:l.getBoundingClientRect().top,b:r&&r.bottom,h:r&&r.height,txt:l.textContent.trim().slice(0,28)}; });
    const rows={}; items.forEach(i=>{ (rows[Math.round(i.t/4)]=rows[Math.round(i.t/4)]||[]).push(i); });
    Object.values(rows).forEach(r=>{ const bs=r.map(x=>Math.round(x.b)), hs=r.map(x=>Math.round(x.h));
      if(Math.max(...bs)-Math.min(...bs)>1||Math.max(...hs)-Math.min(...hs)>1) bad.push({group:gi,labels:r.map(x=>x.txt),bottoms:bs,heights:hs}); }); });
  return {groups:groups.size,bad}; }"""
def main(path,clicks):
    total=0
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':900})
        pg.route('**/*',lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        pg.goto('file://'+path); pg.wait_for_timeout(500)
        for sel in [None]+clicks:
            if sel: pg.click(sel); pg.wait_for_timeout(200)
            r=pg.evaluate(JS); total+=len(r['bad']); print(f"{sel or '(start)':32} groups={r['groups']:3} misaligned rows={len(r['bad'])}")
            for x in r['bad'][:3]: print('    ',x)
        b.close()
    print('TOTAL misaligned rows:',total); return total
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1],sys.argv[2:]) else 0)
