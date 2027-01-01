"""Fetch public historic map archives for research; keep the source files local."""
import concurrent.futures, pathlib, urllib.request
SLUGS='montecarlo_2019 finland_2019 sweden_2019 portugal_2019 spain_2019 france_2019 germany_2019 wales_2019 estonia_2020'.split()
def get(slug):
 p=pathlib.Path(__file__).parent/(slug+'.xml')
 if not p.exists():
  request=urllib.request.Request(f'https://webappsdata.wrc.com/web/obc/kml/{slug}.xml')
  with urllib.request.urlopen(request,timeout=30) as r: b=r.read()
  assert b.startswith(b'<?xml'),slug
  p.write_bytes(b)
 print(slug,p.stat().st_size)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e:list(e.map(get,SLUGS))
