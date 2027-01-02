# V147 release-check maintenance

The earlier failed GitHub jobs stopped at pre-V132 assumptions: stage buttons
were expected directly inside the chooser, and all non-base routes were opened
as legacy gzip packs. Both tests now exercise current country/Practice
navigation and the production's authenticated loaders, including the full-WRC
worker. Original handling and legacy practice checks are retained. This is a
test-only follow-up to the V147 map correction.

Run using the public repository's current dist/ and assembled asset chunks.
Tests use the real shipped source, ordinary Node browser/worker fixtures and
actual data. No tests replace the shipped physics or skip the current routes.

- Stage entry: all nine country groups and 80 listed WRC routes, actual
  full-WRC launch of Wales SS20, eight Practice direct entries including focus,
  pointer, controller and same-stage restart. Direct-stage, gamepad,
  replay-quick and World paths passed.
- Replay: eight complete original drives, 15,940 m, zero unintended contacts
  and recoveries, 587 matching retained keyframes. One actual full-WRC final
  sector, 50 m, 680 live steps and 30Hz replay; no claim of 1,463 km continuous
  driving.
- Competition: 88 real loader calls (80 full-WRC, seven legacy gzip and one
  base route), 21,120 finite physics ticks, seven historical exact-default
  profiles and seven advanced configurations, 141 checks.
- Turn signs: all 12 original boards and 469 generated boards, aligned with
  actual route centerline and projection.

The six co-located race starts all selected independently in a real Chromium
software-renderer map session (see screenshot/log). The production runtime
and original stage assets are unchanged by this follow-up. Local Node 24
results are not a substitute for a completed GitHub Node 22 workflow. Do not
treat the partial software PC benchmark as a physical-device performance result.

- Full geometry/driving: all eight original complete drives (15,940 m,
  zero wall hits/recoveries) and all 80 real full-WRC production loads
  (1,463,066 m of loaded geometry). 1,471,871 paved quads checked;
  400 separate 120-tick driving checkpoints with zero unintended contacts or
  recoveries, and 80 normal finish gates. Earth/grove finiteness, route
  identity/hash/length/endpoints/ranges, attached elevation and collision
  indices verified. This is checkpoint coverage, not a continuous
  1,463 km playthrough. Local elapsed time was 7m24s under concurrent load.

Other historic acceptance fixtures may still need modernization; do not claim
a fully green GitHub run until the actual jobs have completed. The old
V85 recovery UI fixture did not complete within a bounded local attempt and
is intentionally not bypassed in this change.
