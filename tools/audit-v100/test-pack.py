"""Negative packaging gates without changing the original source or sealed build."""
import copy,json,unittest
from pathlib import Path
from unittest.mock import patch
import importlib.util
spec=importlib.util.spec_from_file_location('pack_v100',Path(__file__).with_name('pack.py'))
pack=importlib.util.module_from_spec(spec);spec.loader.exec_module(pack)
class Gates(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.base,cls.src=pack.source_check()
  cls.ledger=json.loads((pack.DOC/'omission-ledger.json').read_text())
  cls.texts={p:(pack.DIST/p).read_bytes() for p in cls.ledger['scanRoots']}
 def reject_inventory(self,mutate,reason):
  v=copy.deepcopy(self.src);mutate(v)
  with patch.object(pack,'inventory',return_value=v):
   with self.assertRaisesRegex(ValueError,reason):pack.source_check()
 def test_changed_runtime(self):
  self.reject_inventory(lambda v:v[pack.ACTIVE].update(sha256='bad'),'unexpected V99 asset mutation')
 def test_changed_omitted_asset(self):
  p=self.ledger['omissions'][0]['path']
  self.reject_inventory(lambda v:v[p].update(sha256='bad'),'unexpected V99 asset mutation')
 def test_new_asset(self):
  self.reject_inventory(lambda v:v.update({'assets/new.webp':{'bytes':1,'sha256':'bad'}}),'new source assets')
 def test_missing_source(self):
  self.reject_inventory(lambda v:v.pop('assets/cabin.raw.gz'),'missing previous public source')
 def test_added_fingerprint_keeps_asset(self):
  row=next(r for r in self.ledger['omissions'] if r['reason']=='unreferenced-fingerprint')
  texts=dict(self.texts);texts[pack.ACTIVE]+=row['token'].encode()
  self.assertNotIn(row['path'],{r['path'] for r in pack.candidates(self.base,texts)})
 def test_new_alias_reference_rejects(self):
  texts=dict(self.texts);texts['pwa.js']+=b'assets/forest.webp'
  with self.assertRaisesRegex(ValueError,'non-loader reference'):
   pack.candidates(self.base,texts)
 def test_all_network_and_metadata_paths_retained(self):
  runtime=json.loads((pack.DOC/'runtime-paths.json').read_text())
  omitted={r['path'] for r in self.ledger['omissions']}
  self.assertFalse(omitted.intersection(r['file'] for r in runtime['files']))
  self.assertFalse(omitted.intersection(self.ledger['directManifestPaths']))
  expected={'assets/cabin.raw.gz','assets/indices.raw.gz','assets/cabin.json','assets/pace-notes-v1/pace-voice-538d408466876a15.ogg',pack.ACTIVE,pack.PREVIOUS,'sw.js','pwa.js','world-geometry-worker-a030aaa26fbb87cd.js','world-geometry-worker-dc08d8df6ab9e47f.js','assets/rally-audio-35c5b66d841ab8fc.js','assets/rally-audio-4ff254a4801ba00c.js'}
  self.assertTrue(expected.issubset(set(self.base)-omitted))
  self.assertFalse(any(p.endswith(('.wav','.ogg','.mp3','.js','.json')) for p in omitted))
  self.assertEqual(len(omitted),131)
  self.assertEqual(sum(r['bytes'] for r in self.ledger['omissions']),41338381)
if __name__=='__main__':unittest.main()
