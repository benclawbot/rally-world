import json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
html=re.sub(r'<script\b[^>]*>[\s\S]*?</script>','',Path('dist/index.html').read_text(),flags=re.I)
out=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1920,1080),(1440,680),(1280,720),(915,413),(667,375),(390,844),(320,568)]:
  page=b.new_page(viewport={'width':w,'height':h})
  page.set_content(html)
  page.evaluate("""()=>{document.querySelector('#boot').hidden=true;document.querySelector('#hud').hidden=false;document.querySelector('#hud').classList.add('chase-stage-v135');document.querySelector('#demo').hidden=true;document.querySelector('#stat').hidden=false;document.querySelector('#comp-hud').hidden=false;document.querySelector('#chase-stage-v135').hidden=false;document.querySelector('#chase-track-base').setAttribute('d','M4 38 L20 4 L35 15 L26 28 L72 37 L110 8');document.querySelector('#chase-track-fill').setAttribute('d','M4 38 L20 4 L35 15 L26 28 L72 37 L110 8');document.querySelector('#chase-track-fill').setAttribute('stroke-dasharray','42 58');}""")
  panel=page.locator('#chase-stage-v135').bounding_box()
  assert panel and panel['x']>=0 and panel['x']+panel['width']<=w and panel['y']<100
  assert not page.locator('#comp-hud').is_visible() and not page.locator('#stat').is_visible()
  assert page.locator('#chase-stage-clock').is_visible()
  # No overlaps with the existing toolbar; small screens use a second row.
  tools=page.locator('#hud header .tools').bounding_box()
  overlap=panel['x']<tools['x']+tools['width'] and panel['x']+panel['width']>tools['x'] and panel['y']<tools['y']+tools['height'] and panel['y']+panel['height']>tools['y']
  assert not overlap,(w,h,panel,tools)
  out.append({'viewport':[w,h],'panel':panel,'toolbar':tools})
  page.close()
 b.close()
Path('docs/audit-v135/hud-layout.json').write_text(json.dumps(out,indent=2))
print('PASS',len(out),'responsive layouts')
