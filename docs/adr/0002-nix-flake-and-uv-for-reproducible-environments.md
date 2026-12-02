# 0002. Nix flake and uv for reproducible environments

- Status: Accepted
- Date: 2026-12-02

## Context

Experiments must be reproducible on the reference NixOS workstation and in CI. The environment
has two kinds of dependencies: system-level (Python interpreter, llama.cpp, Vulkan tools, linters)
and Python packages (LangChain, LangGraph, Pydantic, pytest, ruff). Global installs are not
allowed.

## Decision

Split ownership by layer, with one lockfile per layer:

- **Nix flake** (`flake.nix`, `flake.lock`) provides system tools and the Python 3.13
  interpreter, pinned to a nixpkgs commit from the `nixos-26.11` release branch.
- **uv** (`pyproject.toml`, `uv.lock`) manages Python packages. In the dev shell,
  `UV_PYTHON_DOWNLOADS=never` and `UV_PYTHON` force uv to use the Nix interpreter, and the shell
  hook runs `uv sync --frozen`, which fails if the lockfile is stale instead of silently
  re-resolving.
- CI runs the same uv lockfile directly on Ubuntu (fast feedback) and also runs
  `nix flake check` plus the tests inside `nix develop` (the reference path).

## Alternatives considered

- **Python packages from nixpkgs** (`python313.withPackages`). Fully hermetic, but nixpkgs lags
  fast-moving packages such as LangChain and LangGraph, and pinning a specific version means
  writing overrides. It also locks out contributors without Nix.
- **uv alone, with a downloaded Python.** Simple, but leaves non-Python tools (llama.cpp with
  Vulkan, vulkan-tools) unmanaged, and downloaded CPython builds are a second interpreter on
  NixOS.
- **`uv2nix`.** Turns `uv.lock` into Nix derivations. Hermetic, but adds a layer of tooling that
  is not justified at this stage. Revisit if wheel compatibility becomes a problem.
- **Ruff from nixpkgs.** Would differ from the version CI uses. Keeping ruff and pytest in
  `uv.lock` gives a single source of truth.

## Consequences

- Two lockfiles to keep in sync with their manifests; both are committed.
- Prebuilt wheels assume a conventional Linux layout. On NixOS, executables from wheels (such
  as `ruff`) need `nix-ld`, which the reference host enables. The dev shell also exports
  `LD_LIBRARY_PATH` with `libstdc++` and `zlib` for compiled extensions. A NixOS host without
  `nix-ld` cannot run wheel-provided executables.
- The nixpkgs pin is updated deliberately with `nix flake update`, in its own commit.
