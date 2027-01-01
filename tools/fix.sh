#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

ruff check --fix --exit-zero --quiet
ruff format
