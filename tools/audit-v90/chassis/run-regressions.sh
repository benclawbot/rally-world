#!/usr/bin/env bash
# Exact integration regression driver, read-only on candidate and baseline.
# Usage: run-regressions.sh ROOT V88_ROOT V82_RUNTIME CANONICAL_ROOT AUDIT_ROOT OUTPUT_DIR
set -u
root=$(realpath "$1"); v88=$(realpath "$2"); v82=$(realpath "$3"); can=$(realpath "$4"); audit=$(realpath "$5"); out=$(realpath -m "$6")
here=$(dirname "$(realpath "$0")")
mkdir -p "$out"; failed=0
sha256sum "$root/dist/rally.js" > "$out/hash.txt"
run() {
 local name=$1;shift
 "$@" > "$out/$name.log" 2>&1
 local result=$?
 echo "$name exit=$result" | tee -a "$out/status.txt"
 ((result==0)) || failed=1
}
: > "$out/status.txt"
run speed node "$can/tools/car/test_speed_envelopes.cjs" "$root/dist/rally.js" "$root/dist"
run clock node "$audit/v88-vehicle/test_v85-v88-maintained.cjs" "$root/dist/rally.js" "$v82" "$root/dist/assets"
# Same chassis calibration for healthy damage-mode parity; the separate
# test_chassis.cjs explicitly compares actual stop/steer/handbrake envelopes
# against V88, rather than demanding unchanged intended chassis response.
run damage node "$audit/v88-vehicle/test_full_compat.cjs" "$root/dist/rally.js" "$root/dist" "$root/dist/rally.js"
run wheel node "$can/tools/full-damage/physics/test_wheel.cjs" "$root/dist/rally.js" "$root/dist"
run integrity node "$audit/v88-vehicle/test_integrity.cjs" "$root"
cd "$root"
run geometry node "$can/tools/test_full_geometry_drive.cjs"
run replay node "$can/tools/test_player_replay.cjs"
run rain-physics node "$can/tools/rain-v86/test.cjs" "$root/dist/rally.js"
run rain-renderer-contract node "$can/tools/rain-v86/renderer-contract.cjs" "$root/dist/rally.js"
run rival-contact node "$audit/v87-rival/contact-qa.cjs" "$root/dist/rally.js" "$root"
run resident-trials env SKIP_RELOCATION_PREWARM=1 node "$audit/v87-qa/resident-all.cjs" "$root"
exit "$failed"

