#!/usr/bin/env python3
"""Tarmac coverage regression plus generated-shader checks; separate from native GPU proof."""
from pathlib import Path
import sys, unittest, importlib.util, subprocess, tempfile, re
mod=importlib.util.spec_from_file_location('asphalt',str(Path(__file__).with_name('apply-asphalt.py')));imp=importlib.util.module_from_spec(mod);mod.loader.exec_module(imp)
BASE=Path(sys.argv.pop(1));p=Path(__file__).parent
def coverage(offset,hw,fw):
 fw=max(.00001,fw)
 return max(0,min(1,(min(hw,abs(offset)+fw/2)-max(-hw,abs(offset)-fw/2))/fw))
class Cover(unittest.TestCase):
 def test_analytic_integral(self):
  for half in [.0044,.0175,.033,.249,.39]:
   for span in [.004,.04,.15,.45,1.4]:
    # A band integrates to twice its half-width despite perspective. A former
    # distance-softened edge widened instead and would fail this test.
    limit=half+span/2+.01;step=2*limit/4000
    area=sum(coverage(-limit+(i+.5)*step,half,span)*step for i in range(4000))
    self.assertAlmostEqual(area,2*half,delta=.000025)
 def test_subpixel_phase(self):
  for span in [.01,.04,.09,.4,1.1]:
   for phase in [-.45,-.10,0,.23,.49]:
    acc=sum(coverage((i+phase)*span,.033,span)*span for i in range(-60,61))
    self.assertAlmostEqual(acc,.066,places=9)
 def test_real_input(self):
  a=BASE.read_text();b=imp.patch(a)
  # No geometry, traffic, post-process or timing changes; no new texture calls.
  for fn in ['texture(','textureGrad(','textureLod(','texelFetch(','drawElements(','drawArrays(']:
   self.assertEqual(a.count(fn),b.count(fn),fn)
  with self.assertRaises(ValueError):imp.patch(b)
 def test_stages(self):
  with tempfile.TemporaryDirectory() as td:
   temp=Path(td); updated=temp/'candidate.js';updated.write_text(imp.patch(BASE.read_text()))
   for tag,src in [('a',BASE),('b',updated)]:
    subprocess.run(['node',str(p/'compile-models.cjs'),str(src),str(temp/tag)],check=True)
   for code in ['fin','sar','wal','swe']:
    self.assertEqual((temp/'a'/f'{code}.frag').read_bytes(),(temp/'b'/f'{code}.frag').read_bytes(),code)
   for code in ['fir','ger','alp','por']:
    a=(temp/'a'/f'{code}.frag').read_text();b=(temp/'b'/f'{code}.frag').read_text()
    self.assertNotEqual(a,b);self.assertNotIn('vec3(1.,0.,1.)',b)
    self.assertIn('rwPaveBand102',b)
   self.assertIn('black*(1.-deposits)',(temp/'b/por.frag').read_text());self.assertIn('pavedShare=1.-crust',(temp/'b/alp.frag').read_text())
if __name__=='__main__':unittest.main(verbosity=2)
