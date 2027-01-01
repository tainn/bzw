#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

tools/parallel.sh "ruff format --check" "ruff check" "ty check"

tests=()
for version in ${PYTHON_VERSIONS}; do
  tests+=("tools/test.sh ${version}")
done
tools/parallel.sh "${tests[@]}" tools/smoke.sh
