alias s := sync
alias f := fix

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
