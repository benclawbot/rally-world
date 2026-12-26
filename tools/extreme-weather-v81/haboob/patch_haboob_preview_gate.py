#!/usr/bin/env python3
"""Preserve exact V80 air/soil behavior outside ?extremeV81=1.
Apply AFTER the shared renderer installer and pass an exact V80 baseline.
"""
import sys
from pathlib import Path
p,v80=map(Path,sys.argv[1:]);s=p.read_text();old=v80.read_text()
assert 'RALLY_EXTREME_SHARED_VOLUME_V81' in s and 'RALLY_EXTREME_HABOOB_V81' in s
assert 'RALLY_EXTREME_HABOOB_V81' not in old
a=old.index('function rallyAirWeather(gl,stage,small){')
b=old.index('\nfunction Hs(r,e){',a)
legacy=old[a:b].replace('function rallyAirWeather(gl,stage,small){','function rallyAirWeatherV80(gl,stage,small){',1)
# Exact legacy air renderer definition, not a changed shader path, ensures the
# normal release continues its old rainfall/snow/dust and performance.
a='function rallyAirWeather(gl,stage,small){';assert s.count(a)==1
s=s.replace(a,legacy+'\n'+a)
a='airWeather=rallyAirWeather(t,terrain,l)'
assert s.count(a)==1;s=s.replace(a,'airWeather=(extremeVolume?rallyAirWeather:rallyAirWeatherV80)(t,terrain,l)')
a='if(d>.001)e.sandstorm.soil=globalThis.RallyExtremeHaboobV81.soil('
assert s.count(a)==1
s=s.replace(a,'if(d>.001&&typeof location!=="undefined"&&new URLSearchParams(location.search).get("extremeV81")==="1")e.sandstorm.soil=globalThis.RallyExtremeHaboobV81.soil(')
p.write_text(s)
