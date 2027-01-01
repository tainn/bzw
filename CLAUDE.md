# CLAUDE.md

Python library for strictly typed creation of BZFlag world files (`.bzw`), checked and tested in Docker against the
real BZFlag server.

## Commands

Everything runs in containers, so the host needs only Docker and `just`. Never install Python, uv or BZFlag for it on
the host. Each recipe starts a container and removes it when done. Only `just outdated` has network access.

- `just fix`: lint fixes and formatting, then everything in `just check`. Run it after every change and resolve
  everything it reports. The configuration is strict on purpose: fix the code instead of loosening it.
- `just check`: the same without changing files: formatting, lint, types, tests on every Python and the smoke check.
- `just test <arguments>`: only the tests, on the newest Python. Arguments go to pytest, e.g. `just test -k links`.
- `just smoke`: builds the wheel, installs it into a clean environment with the oldest Python and lets the server load
  a world made with it.
- `just run <script>`: runs a script with the module, or opens the interpreter without one. `bzfs` is in the image
  too.
- `just build`: wheel and source distribution into `dist`.
- `just outdated`: newer releases of the pinned dependencies.
- `just container-build`: rebuilds the image. Run it after changing the `Containerfile` or the dependencies.
- `just container-prune` wipes all unused Docker data on the machine, other projects' included: leave it to the user.

## Strictness

- ruff runs with all rules, and ty with all rules as errors. Only the rules about missing docstrings, copyright
  headers and what the formatter decides are off. To silence a rule on a single line, use `# ruff: ignore[<rule>]` or
  `# ty: ignore[<rule>]`.
- Tests fail on any warning and below 100 % branch coverage, on every supported Python.
- `tests/server.py` loads worlds into `bzfs` and returns every line of its output that is not known to be harmless.
  The server skips most mistakes of a map silently or with a debug message, so never judge a world by the exit code
  alone.
- `tests/test_parameters.py` proves that each parameter of each object changes what the server loads. A new parameter
  takes part automatically, but may need a value in `tests/samples.py`.
- `tests/test_random_worlds.py` generates worlds from the type hints, with the strategies in `tests/strategies.py`. A
  new constrained type needs a strategy there. Problems that it finds become checks in the library where possible.
- `tests/test_typing.py` holds calls that must fail for the type checker. An ignore comment without an error is an
  error.
- `tests/test_docstrings.py` requires a docstring for everything public: classes, their parameters and methods, types
  and the members of enums, unless their names already say it all.
- The examples of `readme.md` are run, and the server loads the worlds they create.

## Structure

- `src/bzw/elements.py`: the base of all objects. It checks the fields of an object against their type hints when it
  is created, and writes them in their order, each under its name without underscores or the keyword in its
  `parameter`.
- `src/bzw/checking.py`: the runtime check of type hints. `src/bzw/values.py`: the types of values and their limits,
  as `Constraint` in `Annotated`.
- `src/bzw/obstacles`: the objects that can be part of a group, composed of the mixins in `placement.py`.
- `src/bzw/contents.py`: the order of a world, with definitions before their first use. `src/bzw/verification.py`: the
  checks that need the whole world.
- `src/bzw/colors.py`, `textures.py`, `variables.py` and `flags.py`: names taken from the source of BZFlag.
- `src/bzw/compatibility.py`: what the oldest supported Python lacks.
- `src/bzw/__init__.py`: everything that is public.
- `tools`: the scripts behind the recipes. They run inside the container.

## Conventions

- Objects are frozen dataclasses with parameters by name. Only a type with a single obvious value takes it by
  position.
- Users of the library read its docstrings in their editors, so everything public has one. A parameter has its own
  right below the field, and says what it does in the game, with its unit. Everything internal has none, like
  comments.
- A rule about one value belongs into its type, and one about several values of an object into its `problems`.
- Reject what the server would reject, drop or ignore. Leave out what has no effect in BZFlag, and list it in
  `readme.md`.
- `Metadata` is the one exception: BZFlag ignores it with warnings, but it follows an open proposal
  (BZFlag-Dev/bzflag#361) that bzo already reads. Keep to the fields of the proposal and its discussion, and adapt
  it once BZFlag reads it itself.
- The source of BZFlag is the reference for the format, since its documentation is incomplete and partly wrong.

## Versions

- Python versions, uv and BZFlag are pinned in the `Containerfile`, everything else in `pyproject.toml`. uv and its
  build backend share a version. Lockfiles are not committed.
- The library supports every Python that still gets security fixes, and its tests run on all of them. The oldest one
  sets the version for ruff, ty and `requires-python`. The library itself has no dependencies.
- After an upgrade of BZFlag, compare the colors, textures, variables and flags with its source, and read the changes
  to its parser of worlds and options.
- The version in `pyproject.toml` stays at its default. The tags of the repository carry the real one.
