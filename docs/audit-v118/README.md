# V118 — Responsive trail braking
With Brake Assist on, the force solver reserves some front longitudinal braking capacity while steering so the same physical tyre can still produce lateral force. It also makes the rack respond sooner to braking while cornering and allows a modest (up to 12%) extra high-speed lock under those conditions. Neither force capacity, nominal grip, drivetrain nor yaw integration changes. The direct-pressure mode and hydraulic rear-only handbrake behavior are preserved; steering sensitivity and balance still work. The service-brake reserve fades at low speed, during a real slide or hydraulic lever use.

## Evidence
- 756 matched brake/turn trials, seven cars, nine actual stage grip profiles, 70/95/125 km/h.
- Full pedal mean heading after 0.9s: 13.087° → 16.549° (+26.5%); mean heading after 0.2s: 0.340° → 0.753°. Progressive trail braking: 14.537° → 16.717° (+15%). In the full-pedal turning fixture mean exit speed was 65.832→68.106 km/h, the expected tradeoff of allocating a little more grip to cornering rather than longitudinal braking. Straight stopping distance remains unchanged.
- Zero heading regressions in the specified sweep; max front assisted slip 0.148 and sideslip 6.59°. 449,309 individual combined-slip force budget checks passed.
- 252 straight stops, 63 direct-pressure turning trajectories, 63 pure handbrake cases and 21 acceleration sprints through 28s bit-identical to V117. Mirrors, steering/balance settings, timestep checks pass.
- On 192 identical open-loop, packed-stage late-brake bend tests, contacts 84→82 and clean exits 115→120, with 8 individual regressions in contacts. These intentionally challenging tests are comparative, not an autonomous-driving claim. All 16 separate lever hairpin tests stayed clean.
- 120 prior fullscreen/navigation/offline cache checks pass. Eight complete real-stage drive/replay tests pass; 15,940m driven, 587 keyframes; jump and replay audio checks passed.
- No added render passes, materials or textures. Physical controller feel and PC FPS require actual device testing.

Reproduce: `node tools/audit-v118/test-brake-turn.cjs`, `node tools/audit-v118/test-real-bends.cjs`, `node tools/fullscreen-v117/test.cjs`, `node tools/audit-v114/test-finish-all-stages.cjs`. The immutable baseline is V117 content-addressed runtime. The exact patch is in `tools/audit-v118/brake-turn.patch`; the complete result JSONs are alongside this document.

Additional actual Open World verification: 56 matched world-road braking simulations, all seven cars and real sampled tarmac, gravel, sand and snow, 90 km/h, two service pressures. Mean heading increased 11.707° → 14.386° (+22.9%), with zero collisions or airborne cases on either candidate, no front wheel lock, maximum sideslip 5.18°. Run `node tools/audit-v118/test-world-braking.cjs`.
