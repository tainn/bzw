#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

jobs=()
for command in "$@"; do
  ${command} &
  jobs+=("${!}")
done

status=0
for job in "${jobs[@]}"; do
  wait "${job}" || status=1
done
exit "${status}"
