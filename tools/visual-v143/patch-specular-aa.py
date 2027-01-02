#!/usr/bin/env python3
"""Pixel-footprint specular broadening for existing ground/water materials.
No new passes, textures, sampler bindings or car-shader modifications.
"""
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:3]);s=src.read_text()
def repl(a,b,count=1):
 global s
 assert s.count(a)==count,(s.count(a),a)
 s=s.replace(a,b)
# Add bounded, isotropic GGX normal variance in roughness^4 space.
# Neighbourhood discontinuities broaden/attenuate only; no artificial sparkle.
normalVariance='min(.12,.22*(dot(dFdx(n),dFdx(n))+dot(dFdy(n),dFdy(n))))'
repl('float rough=clamp(phMaterialRoughness,.48,.98),a=rough*rough,a2=a*a;',f'float rough=clamp(phMaterialRoughness,.48,.98),a=rough*rough,a2=min(1.,a*a+{normalVariance});')
# All three are one actual shader and V64 exact old/new replacement templates.
# Preserve matching in optimized world shader.
repl('float a=r*r,a2=a*a,den=',f'float a=r*r,a2=min(1.,a*a+{normalVariance}),den=',3)
# Preserve approximate integrated Phong lobe energy by scaling peak with exponent.
# Resolved normals (zero variance) reproduce original exactly; wider unresolved
# footprints lower peak and widen highlight rather than changing texture colour.
repl('vec3 H=normalize(sunlight-V);c+=keyLight*(.034+.29*water)*shadow*pow(max(.0,dot(H,micro)),24.);',
     'vec3 H=normalize(sunlight-V);float rwSpecVarianceV143=min(.18,.25*(dot(dFdx(micro),dFdx(micro))+dot(dFdy(micro),dFdy(micro))));float rwSpecExpV143=24./(1.+24.*rwSpecVarianceV143);c+=keyLight*(.034+.29*water)*shadow*pow(max(.0,dot(H,micro)),rwSpecExpV143)*(rwSpecExpV143+2.)/26.;')
repl('vec3 halfv=normalize(view+normalize(sunlight));float glint=pow(max(0.,dot(wn,halfv)),mix(180.,55.,worldWeather.y));',
     'vec3 halfv=normalize(view+normalize(sunlight));float rwSpecBaseV143=mix(180.,55.,worldWeather.y);float rwSpecVarianceV143=min(.15,.25*(dot(dFdx(wn),dFdx(wn))+dot(dFdy(wn),dFdy(wn))));float rwSpecExpV143=rwSpecBaseV143/(1.+rwSpecBaseV143*rwSpecVarianceV143);float glint=pow(max(0.,dot(wn,halfv)),rwSpecExpV143)*(rwSpecExpV143+2.)/(rwSpecBaseV143+2.);')
dst.write_text(s)
