# Rally World: verified dynamic-resolution cuts (V102 candidate)

**Performance scope:** Preserve desktop Auto image resolution when rendering fewer pixels does not measurably improve cadence. This is not a CPU profiler or a 60 fps promise; frame timings alone cannot tell where a stall came from.

- The existing trigger, emergency safety path, configured min/max, and old fixed/manual/mobile/software policies remain. Both Open World and stages use the same desktop Auto guard. No shaders, render targets, draws or assets are added. A concealed tab or skipped presentation is not a measurement.
- On an ordinary scale cut, ignore eight settling frames and evaluate two visible windows of at least 800 ms / 16 samples. A trimmed mean of the existing nine-frame history covers repeated missed frames, without a single upload spike dominating the trial.
- Keep cuts that show a sustained gain (threshold scales with pixels removed), or reach the frame target. On a persistent 30 Hz plateau, permit a second bounded step: a pixel-bound GPU can miss the same vblank after the first small cut.
- If neither helps, restore the *original* scale, then back off failed retries by 60/120/240/480 visible seconds. A sustained materially worse workload can trigger an earlier test. Emergency downsizing, proven native headroom and allocation-failure rollback retain priority. This mechanism deliberately does not hide severe frame-time collapses by restoring higher resolution.
- Tradeoff: a test momentarily changes resolution. Frame-time A/B is observational; scene/weather changes, refresh quantization, or a mixed workload can alter its verdict. A bound on CPU frametime is not proven. Validate on a fixed route, same device, same scene/time/weather, the benchmark's 1% lows / frame time and output dimensions, ideally repeated A/B runs. The gate is intentionally inactive on software rendering, so headless SwiftShader is coverage, not proof of a physical integrated GPU’s performance.

Original implementation, informed by [Rainline's quality governor](https://github.com/marginsystems/rainline/blob/6b4ce0df5c36631169665a7821c18b1c043569f4/src/render/quality.ts). It is not a copy of Rainline's quality tiers.

## Reproduce

```sh
python3 patch_governor.py V101-derived-input.js candidate.js
node --check candidate.js
node test_governor.cjs V101-runtime.js candidate.js governor-report.json
```

V101 source: `benclawbot/rally-world@db9bcc5d41256a3505a29341a959ad956f0ab2b8`, `dist/rally-e8f096ff53d45195.js`. The patch verifies unique anchors inside the settings closure only. A second application fails closed.

On the isolated candidate: 60 deterministic cadence/regression cases passed, including 23,040 frame-by-frame legacy control comparisons. V101 as the negative control failed the first no-gain case as expected. The existing desktop adaptive test and the 105-case graphics/MSAA policy suite also passed. Example results from an identical 23, 29, 39 or 42 ms CPU-like trace: V101 stepped down to .65 (World) / .60 (stages); candidate made one diagnostic cut, restored .88. Frame rate was unchanged by construction; image area maintained, not extra FPS. A synthetic pixel-bound case still reached .65, and the two-cut cadence plateau kept .72 when it restored 60Hz. Mocked allocation failure at restoration latched the safe scale and did not retry the failed upscale. See governor-report.json for complete traces.
