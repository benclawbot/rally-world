"""Remove V113 fictional numbered marshal boards, but preserve original stage signs.
No asset packs, road, physics, timing, or existing canopy/tape/crowd logic are changed.
Use: python apply.py <candidate-root>
"""
from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'dist/rally.js'
s=src.read_text()
start='  // A real-size numbered marshal checkpoint board: panel, powder-coated frame,'
end='  // Barrier ribbon stretched along the event pocket only, safely outside all'
replacement='  // V114: marshal pockets intentionally have no decorative numbered boards.\n'
def strip(text):
    assert text.count(start)==1 and text.count(end)==1, 'Expected exact V113 marshal-board block'
    i=text.index(start);j=text.index(end,i)
    removed=text[i:j]
    assert 'const boardU=' in removed and 'digit((ordinal+1)%10,.11);' in removed
    assert 'pole(boardU,boardV' in removed and 'rect(boardU,boardV' in removed
    text=text[:i]+replacement+text[j:]
    # Crossing tube faces previously lay on the same plane. Separate the two
    # physical tubes slightly, preserving the canopy shape and preventing
    # overlapping front/back face depth ambiguity at the X joint.
    brace='rod([A,v,top-.42],[-A,v,top],.033,steel);'
    stagger='rod([A,v+.02,top-.42],[-A,v+.02,top],.033,steel);'
    assert text.count(brace)==1
    return text.replace(brace,stagger,1)
src.write_text(strip(s))
# If the regeneratable source/editor script is retained, remove the same block.
for f in (root/'tools').rglob('stage-story.js') if (root/'tools').is_dir() else ():
    v=f.read_text()
    if start in v:f.write_text(strip(v))
print('Removed all fictional numbered checkpoint geometry; cross-braces staggered to avoid coplanarity; existing route signage untouched.')
