#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

directory="$(mktemp --directory)"
trap 'rm --recursive --force "${directory}"' EXIT

tools/build.sh "${directory}/dist"
uv venv --quiet --offline --python="${PYTHON_VERSIONS%% *}" "${directory}/venv"
uv pip install --quiet --offline --no-index --python="${directory}/venv" "${directory}"/dist/*.whl

cp tools/smoke.py "${directory}"
cd "${directory}"
venv/bin/python -I -W error smoke.py smoke.bzw
bzfs -world smoke.bzw -cacheout smoke.bin > /dev/null
test -s smoke.bin
echo "smoke: the installed wheel wrote a world that bzfs loaded"
