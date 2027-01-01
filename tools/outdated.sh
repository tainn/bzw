#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

uv pip list --outdated --python="${VENVS}/${PYTHON_VERSIONS##* }"
