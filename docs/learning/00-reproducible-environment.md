# 00. Reproducible development environment

Milestone: M0. Concepts behind `flake.nix`, `uv.lock` and the CI workflow.

## The problem

"It works on my machine" is a reproducibility failure. For a benchmark project it is worse than
an annoyance: if two runs used different library versions, their numbers are not comparable.
We need every tool and library version to be **declared**, **locked** and **verifiable**.

## Manifest vs. lockfile

| File             | Kind     | Says                                        | Edited by |
| ---------------- | -------- | ------------------------------------------- | --------- |
| `flake.nix`      | Manifest | "Use nixpkgs from the `nixos-26.11` branch" | Human     |
| `flake.lock`     | Lockfile | "...at commit `ddb397f`, with this hash"    | `nix`     |
| `pyproject.toml` | Manifest | "pytest `>=9.2,<10`"                        | Human/uv  |
| `uv.lock`        | Lockfile | "pytest 9.2.0, wheel with this SHA-256"     | `uv`      |

A manifest states **intent** (a range). A lockfile records the **resolution** (exact versions
and content hashes). Committing the lockfile is what makes the environment reproducible. A
lockfile you write by hand is not a lockfile; it must come from the resolver.

## Nix flakes in five ideas

1. **Derivation.** A build recipe whose output path in `/nix/store` is derived from a hash of
   all its inputs. Change any input, get a different path.
2. **Flake.** A directory with `flake.nix` declaring `inputs` (other flakes, such as nixpkgs) and
   `outputs` (dev shells, packages, formatters).
3. **`flake.lock`.** Pins every input to a commit and a `narHash`, so `nix develop` produces the
   same tools on any machine.
4. **`devShells.default`.** What `nix develop` enters: a shell with the listed packages on
   `PATH` and the environment variables we set.
5. **Git awareness.** Flakes only see files tracked by Git. A new, untracked `flake.nix` is
   invisible to `nix` until it is `git add`-ed. This trips everyone up once.

## Why Nix *and* uv

```mermaid
flowchart TB
    FL[flake.lock] --> NX[nix develop]
    NX --> PY[Python 3.13 interpreter]
    NX --> UV[uv binary]
    NX --> ML[markdownlint-cli2, nixfmt]
    UL[uv.lock] --> SY[uv sync --frozen]
    UV --> SY
    PY --> SY
    SY --> VE[.venv: pytest, ruff, ...]
```

Nix is excellent at system tools and slow to track fast-moving Python libraries. uv is excellent
at Python libraries and does not manage system tools. Each owns one layer
([ADR 0002](../adr/0002-nix-flake-and-uv-for-reproducible-environments.md)). The glue:

- `UV_PYTHON_DOWNLOADS=never` stops uv from downloading its own CPython;
- `UV_PYTHON` points uv at the Nix interpreter;
- `uv sync --frozen` installs exactly what the lockfile says and fails if it is stale.

## NixOS and prebuilt wheels

PyPI wheels such as `ruff` ship native binaries that expect the dynamic loader at
`/lib64/ld-linux-x86-64.so.2` and libraries in `/usr/lib`. NixOS has neither by default. Two
mechanisms bridge the gap:

- **`nix-ld`** installs a shim loader at that path. It is enabled on the reference host
  (a host-level setting, not something this repository changes).
- **`LD_LIBRARY_PATH`** in the dev shell exposes `libstdc++` and `zlib` for compiled Python
  extensions.

## Supply-chain hygiene in CI

- `permissions: contents: read`. The workflow token starts with no write access (default-deny).
- `persist-credentials: false`. The checkout does not leave the token in `.git/config`.
- Actions pinned to **commit SHAs**: a tag like `v7` can be moved to malicious code; a SHA
  cannot. The trailing `# v7.0.1` comment keeps it readable.

## The `info` command

`cyber-agent-lab info` prints the environment fingerprint as JSON: package version, Python,
platform and Git commit plus a `dirty` flag. A result produced from a dirty tree cannot be traced
back to an exact commit, so future run records will store this flag.

## Reproduce by hand

```sh
nix flake metadata             # shows the locked nixpkgs revision
nix develop                    # enter the shell
command -v python ruff pytest  # all three resolve inside .venv
uv tree                        # dependency tree from uv.lock
cyber-agent-lab info
pytest -v
```

## Exercises

1. Run `cyber-agent-lab info` with a clean tree, then after editing any file. Which field
   changes? Why should a benchmark refuse to publish results when it is `true`?
2. Change `pytest>=9.2,<10` to `pytest>=9.3` in `pyproject.toml` without touching `uv.lock`, and
   run `uv sync --frozen`. Read the error, then run `uv lock` and compare `git diff uv.lock`.
   Restore both files afterwards.
3. Create `scratch.nix`, leave it untracked, and reference it from `flake.nix`. Observe the
   error, then explain it using idea 5 above.
4. Add a `--compact` flag to the `info` subcommand that prints the JSON on one line. Write the
   test first in `tests/unit/test_cli.py`.
5. Open `.github/workflows/ci.yml` and find the `persist-credentials` lines. What could a
   compromised later step do with the token if they were removed?
