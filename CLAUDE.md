# CLAUDE.md

Project instructions for Claude Code. These refine the machine-wide rules; they never relax them.

## What this repository is

A local-first research lab that evaluates small language models on synthetic, offline
cybersecurity challenges, and a **study project** for its author. Explain decisions while
implementing, and leave the exercises in `docs/learning/` for the author to solve.

## Commands

All commands run inside `nix develop` (or prefixed with `uv run` outside it).

| Task             | Command                       |
| ---------------- | ----------------------------- |
| Tests            | `pytest`                      |
| Lint             | `ruff check .`                |
| Format           | `ruff format .`               |
| Markdown lint    | `markdownlint-cli2 "**/*.md"` |
| Nix check/format | `nix flake check` / `nix fmt` |
| Env fingerprint  | `cyber-agent-lab info`        |

## Hard boundaries

- Never call commercial LLM APIs, and never add one as a fallback.
- The inference server binds to `127.0.0.1` only.
- Never expose a host shell, the Docker socket, the network or personal directories to a model.
  Tools have narrow, typed interfaces; limits are enforced in code and infrastructure, not prompts.
- Never automate accounts, submissions or scraping on public CTF or training platforms.
- No interface accepts arbitrary external targets.
- Never fabricate benchmark results; label synthetic examples as such.

## Conventions

- Add a dependency in the same commit as the first code that uses it; commit lockfiles with it.
- System tools go in `flake.nix`, never global installs.
- No empty placeholder modules or directories; create them with their first real file.
- Significant decisions get an ADR in `docs/adr/`.
- Do not push; the author reviews commits first.
