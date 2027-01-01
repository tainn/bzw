export HOST_UID := `id --user`

toolchain := "docker compose run --rm toolchain"
network := "docker compose run --rm network"

alias f := fix
alias c := check
alias t := test
alias s := smoke
alias r := run
alias b := build
alias o := outdated
alias cb := container-build
alias cdw := container-down
alias cp := container-prune-dev
alias c0 := container-prune

# command list
default:
    @just --list --unsorted

# ruff lint && fmt && _check
fix:
    {{ toolchain }} tools/fix.sh
    @just check

# ruff lint && fmt && ty && tests on every python && smoke check
check:
    {{ toolchain }} tools/check.sh

# tests on the newest python, optionally with arguments of pytest
test *args:
    {{ toolchain }} pytest {{ args }}

# smoke check of the built wheel
smoke:
    {{ toolchain }} tools/smoke.sh

# python with the module and bzfs at hand, optionally with a script and its arguments
run *args:
    {{ toolchain }} python {{ args }}

# wheel and source distribution into dist
build:
    {{ toolchain }} tools/build.sh dist

# newer releases of the pinned dependencies
outdated:
    {{ network }} tools/outdated.sh

# container build && _prune-dev
container-build:
    docker compose build --pull
    @just container-prune-dev

# container down
container-down:
    docker compose --profile="*" down --remove-orphans
    @just container-prune-dev

# container prune of replaced images and unused build cache; keeps images and volumes
container-prune-dev:
    docker image prune --force --filter="label=project=bzw"
    docker builder prune --force

# container prune of everything on the machine
container-prune:
    docker compose --profile="*" down --volumes --remove-orphans
    docker system prune --all --force --volumes
