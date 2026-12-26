# V81 controlled storm polish
This is an isolated, opt-in prototype, not a release. The previous 8fa2 runtime candidate remains intact. 
Prior base full runtime SHA256: 8fa2bc019e391460934bf2d475f3fc1f80760bbe2b0934b6f24b9a56898c2290.
New runtime SHA256: 1410bdd57dc4d30f4627bc8c28487f276c9040012675aa38b48c293ce566364a.
Rebuild using original exact V80 base and original archived 8fa2 sources (included as v81-extreme-source-8fa2.tar.gz; follow its INTEGRATE.md). Preserve the old 8fa2 shared module as extreme-volume-8fa2.js before replacing it with this new source. Once 8fa2 base runtime restored, use:
```
python extreme-next/render/install_polish.py extreme-next/render/candidate.js extreme-next/render/candidate-polish.js
node --check extreme-next/render/candidate-polish.js
sha256sum extreme-next/render/candidate-polish.js
```
Exact full source compressed copy is also included for immediate reproducibility.
Polish retains one low-resolution AABB-scissored bounded raymarch and color-only depth-aware composite. Larger connected asymmetric parent storm cloud, layered local top billows and narrower lower tornado funnel. Haboob has organic multiscale front turbulence, flow-advected wake, terrain-coupled grit with existing draw budget. 
Previous amber paint appearance is restored with a capture-only sky radiance dust approximation: analytic clipped slab length plus one optical density mean, original V80 mineral colour, no main-camera or repeated material marches and no paint modification. Existing probe and mirror passes only, no extra draw/texture. Clear opt-in and default mode should be pixel-identical (independent actual QA separately). Current native exact volume and composite linked; actual probe-only inside native hood ROI R/B=.802 vs V80=.883 / old V81=.591. Physical PC FPS not measured.
All source assets locally authored. No new external dependencies. No publication.
