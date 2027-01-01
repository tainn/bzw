#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

output="${1}"
uv build --offline --clear --out-dir="${output}"
