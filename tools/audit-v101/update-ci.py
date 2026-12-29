"""Install V101 gates on either known V100 workflow without touching other steps.
In the richer GitHub checkout keep the existing atlas restoration, all prior
game checks, and verify the 112 pinned historical files using V101 pack.py.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'.github/workflows/rally-acceptance.yml'
s=p.read_text();a='      - name: Verify V100 '
b='''      - name: Verify V101 garage identity, tier changes, races and retry
        run: |
          node tools/audit-v101/test-garage.cjs dist
          node tools/audit-v101/test-ui.cjs
          node tools/test_garage_entry.cjs
      - name: Verify V101 release headroom, exact archive and preserved V100 source history
        run: |
          python3 tools/audit-v101/test-pack.py
          python3 tools/audit-v101/pack.py "$RUNNER_TEMP/rally-v101-static"
          node tools/audit-v101/test-garage.cjs "$RUNNER_TEMP/rally-v101-static"
'''
if not s.endswith(b):
 assert s.count(a)==1 and 'V101 garage identity' not in s
 suffix=s[s.index(a):].strip()
 assert suffix in [
 '''- name: Verify V100 reviewed deployment projection and fail-closed dependency gates
        run: |
          python tools/audit-v100/test-pack.py
          python tools/audit-v100/pack.py "$RUNNER_TEMP/rally-v100-static"''',
 '''- name: Verify V100 exact hosted projection and portable source-history gates
        run: python3 tools/audit-v100/github-build.py "$RUNNER_TEMP/rally-v100-static" --self-test'''], 'unrecognised V100 gates, review manually'
 p.write_text(s[:s.index(a)]+b)
