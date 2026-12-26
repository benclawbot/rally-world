# Reproducible V81 build
Use a temporary copy of this tool directory; do not modify the tracked history.
The canonical base is `dist/rally-33ea156c3991f474.js` (V80).

```sh
# From the repo root:
base="$(pwd)/dist/rally-33ea156c3991f474.js"
work="$(mktemp -d)"
cp -R tools/extreme-weather-v81/. "$work/"
cd "$work"
cp "$base" render/fields.js
cp render/extreme-volume.js render/extreme-volume-polished.js
cp render/extreme-volume-8fa2.js render/extreme-volume.js
python3 tornado/install.py render/fields.js
python3 haboob/install_haboob.py render/fields.js
python3 render/install_extreme_renderer.py render/fields.js render/candidate.js
python3 haboob/patch_haboob_preview_gate.py render/candidate.js "$base"
cp render/extreme-volume-polished.js render/extreme-volume.js
python3 render/install_polish.py render/candidate.js render/candidate-polish.js
python3 install_preview_entry.py render/candidate-polish.js rally.js
node --check rally.js
sha256sum rally.js
node test_preview_entry.cjs render/candidate-polish.js rally.js
node test_preview_navigation.cjs rally.js
```

Expected V81 release runtime SHA-256: `fcde89108b3a56aba890fcc28830438fbeb245b7188953f5a9e802eb11de16f7`.
See [the final storm preview documentation](../../docs/extreme-weather-v81/README.md) for matched native capture evidence, known limitations and links.
