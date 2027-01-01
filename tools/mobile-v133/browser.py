"""Chromium layout regression of the actual shipped HTML/CSS, with JS disabled.
The full game-entry input test is test-entry.cjs; this test isolates responsive
layout from GPU capability and startup. Pass the prior index HTML if desired.
"""
import os,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
html=(root/'dist/index.html').read_text()
old=Path(sys.argv[1]).read_text() if len(sys.argv)>1 else None
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/tmp/rally-chromium/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 results=[]
 for width,height in [(915,413),(854,393),(667,375),(568,320),(390,844),(360,640),(320,568)]:
  page=browser.new_page(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,device_scale_factor=1)
  def layout(markup):
   import re
   # Preserve all CSS and real control DOM but do not boot a graphics context.
   clean=re.sub(r'<script\b[^>]*>[\s\S]*?</script>','',markup,flags=re.I)
   page.set_content(clean,wait_until='domcontentloaded')
   page.evaluate("""() => {document.querySelector('#boot').hidden=true;document.querySelector('#hud').hidden=false;document.querySelector('#touch').hidden=false;document.querySelector('#demo').hidden=true}""")
   return [page.locator('#mobile-stick').bounding_box(),page.locator('#mobile-handbrake').bounding_box()]
  baseline=layout(old) if old else None
  stick,hb=layout(html)
  assert stick['x']>=27 and stick['x']+stick['width']<hb['x'],(width,height,stick,hb)
  assert stick['y']>=0 and stick['y']+stick['height']<=height+1,(width,height,stick)
  assert hb['x']+hb['width']<=width+1 and hb['y']+hb['height']<=height+1,(width,height,hb)
  if baseline: assert stick['x']>baseline[0]['x'] and stick['width']>baseline[0]['width']
  if width in [915,390]:page.screenshot(path=str(root/'docs/audit-v133'/f'layout-{width}.png'))
  results.append({'viewport':[width,height],'oldStick':baseline[0] if baseline else None,'stick':stick,'handbrake':hb})
  page.close()
 browser.close()
 print(json.dumps(results,indent=2))
