"""Never mutate real source or release files to test negative packaging gates."""
import copy,importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('pack101',Path(__file__).with_name('pack.py'))
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
class Packing(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.base,cls.src=p.source_check()
  cls.ledger=json.loads((p.DOC/'omission-ledger.json').read_text())
  cls.texts={f:(p.DIST/f).read_bytes() for f in cls.ledger['scanRoots']}
 def deny(self,mutate,why):
  new=copy.deepcopy(self.src);mutate(new)
  with patch.object(p,'inventory',return_value=new):
   with self.assertRaisesRegex(ValueError,why):p.source_check()
 def test_unapproved_asset(self):self.deny(lambda s:s.update({'assets/unapproved.webp':{'bytes':1,'sha256':'bad'}}),'source assets')
 def test_missing_source(self):self.deny(lambda s:s.pop('assets/cabin.raw.gz'),'missing previous')
 def test_corrupt_omitted_source(self):self.deny(lambda s:s[self.ledger['omissions'][0]['path']].update(sha256='bad'),'unexpected V100')
 def test_corrupt_current_runtime(self):self.deny(lambda s:s[p.ACTIVE].update(sha256='bad'),'immutable/canonical')
 def test_corrupt_editable_runtime(self):self.deny(lambda s:s['rally.js'].update(sha256='bad'),'immutable/canonical')
 def test_changed_shell(self):self.deny(lambda s:s['index.html'].update(sha256='bad'),'shell edits')
 def test_corrupt_previous_public_runtime(self):self.deny(lambda s:s[p.PREVIOUS].update(sha256='bad'),'unexpected V100')
 def test_corrupt_retired_source_runtime(self):self.deny(lambda s:s[p.RETIRED].update(sha256='bad'),'unexpected V100')
 def test_corrupt_historical_alias(self):self.deny(lambda s:s['rally-'+p.SOURCE_HISTORY[0][:16]+'.js'].update(sha256='bad'),'changed historical entry')
 def test_portable_history_when_present(self):
  if not p.GH_LAYOUT.exists():self.skipTest('Site source: additional 112-file GitHub history is not present')
  # If the portable manifest is removed alongside its historical files, CI
  # cannot silently fall back to treating the repository as a Site checkout.
  with patch.object(p,'GH_LAYOUT',p.ROOT/'docs/audit-v101/missing-portable-manifest.json'):
   with self.assertRaisesRegex(ValueError,'portable history manifest'):p.source_check()
  rel=json.loads(p.GH_LAYOUT.read_text())['historicalGitHubOnly'][0]['path']
  self.deny(lambda s:s[rel].update(sha256='bad'),'changed historical portable')
  self.deny(lambda s:s.pop(rel),'changed historical portable')
 def test_new_reference_retains_asset(self):
  row=next(r for r in self.ledger['omissions'] if 'token'in r)
  for root in (p.ACTIVE,p.PREVIOUS):
   t=dict(self.texts);t[root]+=row['token'].encode()
   self.assertNotIn(row['path'],{r['path'] for r in p.candidates(self.base,t)})
 def test_new_alias_consumer(self):
  t=dict(self.texts);t['pwa.js']+=b'assets/bark.jpg'
  with self.assertRaisesRegex(ValueError,'non-loader reference'):p.candidates(self.base,t)
 def test_omissions_and_roots(self):
  self.assertEqual(self.ledger['omissions'],json.loads(p.PRIOR_LEDGER.read_text())['omissions'])
  o={r['path'] for r in self.ledger['omissions']};real=json.loads((p.DOC/'runtime-paths.json').read_text())
  for f in self.ledger['directManifestPaths']+[r['file'] for r in real['files']]:self.assertIn(f,set(self.base)-o)
  self.assertTrue({p.ACTIVE,p.PREVIOUS,'assets/cabin.raw.gz','assets/indices.raw.gz','assets/cabin.json','pwa.js','sw.js','world-geometry-worker-a030aaa26fbb87cd.js','world-geometry-worker-dc08d8df6ab9e47f.js','assets/rally-audio-35c5b66d841ab8fc.js','assets/rally-audio-4ff254a4801ba00c.js'}.issubset(set(self.base)-o))
  self.assertFalse(any(f.endswith(('.js','.json','.wav','.ogg','.mp3')) for f in o))
  self.assertNotIn(p.RETIRED,self.base);self.assertIn(p.RETIRED,self.src)
if __name__=='__main__':unittest.main()
