"""Run the checked-in acceptance groups on the actual candidate in an isolated checkout.
Historical parity executables are QA inputs only and are excluded from public staging.
The upstream GitHub Actions runner already has historical dist assets; this helper
also supports a trimmed owned Sites repository using its verified Git history.
"""
from pathlib import Path
import argparse,subprocess,hashlib,time,shutil,json,os,tempfile
import yaml
ap=argparse.ArgumentParser();ap.add_argument('private_workspace',type=Path);ap.add_argument('--pause-file',type=Path);ap.add_argument('--exclude-history',action='store_true');args=ap.parse_args()
root=Path(__file__).resolve().parents[2];slot=args.private_workspace.resolve()
if slot==root or root in slot.parents:raise SystemExit('Choose a fresh workspace outside the source checkout.')
slot.mkdir(parents=True,exist_ok=False)
copied=slot/'repo';copied.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
for name in ['dist','docs','tools','.github','qa','skills']:
 shutil.copytree(root/name,copied/name,ignore=shutil.ignore_patterns('.ci-browser','__pycache__','node_modules'))
for name in ['README.md','wheel-role-audit.json']:
 if (root/name).exists():shutil.copyfile(root/name,copied/name)
inputs=json.loads((root/'docs/audit-v97/native/release-acceptance.json').read_text())['historicalInputs']
for rel,meta in inputs.items():
 target=copied/rel
 if not target.is_file() and not args.exclude_history:
  raw=subprocess.check_output(['git','show',meta['historySource']+':'+rel],cwd=root)
  assert sha(raw)==meta['sha256'];target.write_bytes(raw)
 assert target.is_file() and sha(target.read_bytes())==meta['sha256'],rel
steps=[s for s in yaml.safe_load((copied/'.github/workflows/rally-acceptance.yml').read_text())['jobs']['game-and-offline']['steps'] if 'run' in s]
tmp=slot/'runner-temp';tmp.mkdir();env={**os.environ,'RUNNER_TEMP':str(tmp)};res={'runtime':sha((copied/'dist/rally.js').read_bytes()),'node':subprocess.check_output(['node','--version'],text=True).strip(),'note':'Local cloud run of exact release workflow commands; not a GitHub-hosted result or hardware FPS.','groups':[]}
for i,step in enumerate(steps,1):
 while args.pause_file and args.pause_file.exists():time.sleep(1)
 name=step['name'];print(f'{i}/{len(steps)} {name}',flush=True);start=time.monotonic()
 r=subprocess.run(['bash','-eo','pipefail','-c',step['run']],cwd=copied,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);dur=time.monotonic()-start
 (slot/f'group-{i:02}.log').write_bytes(r.stdout);row={'step':i,'result':r.returncode,'seconds':round(dur,1),'name':name,'logSHA256':sha(r.stdout)};res['groups'].append(row)
 (slot/'release-acceptance.json').write_text(json.dumps(res,indent=2)+'\n');print(f'  rc={r.returncode}; {dur:.1f}s',flush=True)
 if r.returncode:print(r.stdout.decode(errors='replace')[-3500:],flush=True);raise SystemExit(r.returncode)
print(f'PASS all {len(steps)} command groups',flush=True)
