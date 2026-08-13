alias f := fix
alias s := sync

# command list
default:
    @just --list --unsorted

# astral lib sync
sync:
    uv sync

# astral lint && fmt && check
fix:
    ruff check --fix bzw
    ruff format bzw
    ty check bzw
