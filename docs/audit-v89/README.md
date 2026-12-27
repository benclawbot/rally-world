# V89 — World Atlas + PC performance measurement

Exact merged runtime SHA-256 `aa18c3600ce2e5797daad688b53c7c54b1075a5fafb411a24bb9284bfe2631ac`.

The atlas map is a new artwork based on actual Rally World geographical data, not a copied external map. Native game captures: [desktop race](after-1920x1080-race.jpg), [desktop free drive](after-1920x1080-drive.jpg), [small race](after-800x450-race.jpg). See [map source and reproducible checks](../../tools/audit-v89/map/README.md), [terrain derivation and geography invariance](../../tools/audit-v89/cartography/README.md), [progress + benchmark source, measurements and limits](../../tools/audit-v89/performance/README.md).

All 562 road edges, 476 nodes, 12 lakes and eight trial routes exactly retained; 3,267 map round-trip transformations zero error; 121 sampled spawn/elevation pairs unchanged. New atlas 481,908 bytes. Native map UI tested on desktop and compact views, actual 17 CSS-pixel pin tolerance and zoom. Atlas decode lazy on first map open.

The benchmark captures frame submission intervals, not GPU execution or physical display scanout. A 450 ms simulated hitch remains visible across the entire 120-second capture; separate native software browser test saves real measured intervals, including a 3,099 ms stall, and accurately labels software renderer. No physical-PC performance claim. Normal render policy unchanged. Worker test accepts 538/538 actual jobs in positive run, zero fallback; deliberate negative run tests actual fallback.

Raw browser/worker evidence and screenshots are included here. Final consolidated regression results are documented separately.
