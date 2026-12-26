#!/usr/bin/env bash
set -e
# usage: run_case.sh baseline|candidate path/to/runtime storm label [extra environment]
Q="$(cd "$(dirname "$0")" && pwd)"
B=$1 SOURCE=$(realpath "$2") ST=$3 CA=$4
cd "$Q/../../.sites-checkout"
mkdir -p "$Q/$B"
P="$Q/$B/$ST-$CA"
read X Z < <(python -c "import json;q=json.load(open('$Q/extreme-fixtures.json'));p=next(x for x in q['$ST'] if x['label']=='$CA');print(round(p['x']),round(p['z']))")
QA_NPC_LAMPS=1 QA_WORLD=1 QA_WORLD_WORKERS=1 QA_EXTREME_FIXTURE="$Q/extreme-fixtures.json" QA_STORM="$ST" QA_EXTREME_CASE="$CA" WORLD_X="$X" WORLD_Z="$Z" RALLY_WIDTH="${RALLY_WIDTH:-960}" RALLY_HEIGHT="${RALLY_HEIGHT:-540}" RALLY_CAR=works QA_COUNT="${QA_COUNT:-2}" QA_WARM="${QA_WARM:-1}" QA_EXTREME_STATIC="${QA_EXTREME_STATIC:-1}" node "$Q/trace_extreme.cjs" 0 "$P" "$SOURCE" > "$P-trace.log" 2>&1
tail -2 "$P-trace.log"
python "$Q/replay_extreme.py" "$P" normal > "$P-native.log" 2>&1
tail -1 "$P-native.log"
