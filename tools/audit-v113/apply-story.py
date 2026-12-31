from pathlib import Path
import sys
root=Path(sys.argv[1]);file=root/'dist/rally.js';s=file.read_text()
src=(Path(__file__).parent/'stage-story.js').read_text()
anchor='function prepareBackdrop(a){'
assert s.count(anchor)==1 and 'function stageStoryV113(a)' not in s
s=s.replace(anchor,src+'\n'+anchor,1)
anchor=' RallyBarriers.finishTerrain(a["course.json"]);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n stageStoryV113(a);',1)
file.write_text(s)
