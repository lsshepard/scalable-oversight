#!/usr/bin/env bash
# Collect finished pod jobs and terminate their pods.
#   experiments/runpod_collect.sh <state_dir> <parts_dir> [max_minutes]
# Every pod has a state file <state_dir>/<tag>.json (written by `runpod_driver.py up` with
# RUNPOD_STATE set) and runs one job named <tag> that writes
# results/trained/main_out/e2e_<tag>.json. When that job has exited, the result (or, if it is
# missing, the log) is fetched into <parts_dir> and the pod is terminated. Stops when no state
# file is left or after max_minutes.
dir=$1; parts=$2; max=${3:-110}
drv="python $(dirname "$0")/runpod_driver.py"
mkdir -p "$parts"
end=$(( $(date +%s) + max * 60 ))
while [ "$(date +%s)" -lt "$end" ]; do
  left=0
  for f in "$dir"/*.json; do
    [ -e "$f" ] || continue
    tag=$(basename "$f" .json); left=$((left + 1))
    RUNPOD_STATE=$f $drv jobs 2>/dev/null | grep -qE "^$tag +pid +[0-9]+ exit -?[0-9]" || continue
    if RUNPOD_STATE=$f $drv get "results/trained/main_out/e2e_$tag.json" "$parts/e2e_$tag.json" >/dev/null 2>&1 \
       && python -c "import json,sys; json.load(open(sys.argv[1]))" "$parts/e2e_$tag.json" 2>/dev/null; then
      echo "$(date -u +%H:%M) $tag: result fetched"
    else
      RUNPOD_STATE=$f $drv log "$tag" --tail 8000 > "$parts/$tag.failed.log" 2>&1
      echo "$(date -u +%H:%M) $tag: NO RESULT, log saved to $parts/$tag.failed.log"
    fi
    RUNPOD_STATE=$f $drv down 2>&1 | tail -1
    left=$((left - 1))
  done
  [ "$left" -eq 0 ] && { echo "$(date -u +%H:%M) all pods collected"; exit 0; }
  sleep 90
done
echo "$(date -u +%H:%M) time limit reached; still running: $(ls "$dir" 2>/dev/null | tr '\n' ' ')"
