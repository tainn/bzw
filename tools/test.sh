#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

version="${1}"
export COVERAGE_FILE="/tmp/coverage-${version}"

"${VENVS}/${version}/bin/pytest" --cov --quiet
