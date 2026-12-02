# Contributing

Thanks for your interest. This is primarily a personal research and learning project, but issues
and focused pull requests are welcome.

## Ground rules

- Everything is written in **English (en-US)**: code, comments, docs and commit messages.
- Respect the [ethical scope](README.md#ethical-scope) and the [security policy](SECURITY.md).
- Never commit credentials, model weights (`*.gguf`), raw run logs or content from third-party
  training platforms.
- Never present synthetic or estimated numbers as measured results.

## Development environment

```sh
nix develop        # enters the shell, syncs .venv from uv.lock
pytest             # tests
ruff check .       # lint
ruff format .      # format
markdownlint-cli2 "**/*.md"
nix fmt            # format flake.nix
```

Without Nix, prefix Python commands with `uv run` after `uv sync --frozen`.

## Dependencies

- Python packages: `uv add <pkg>` (or `uv add --dev <pkg>`), then commit `pyproject.toml` and
  `uv.lock` together. Add a dependency in the same change as the first code that uses it.
- System tools: add them to `flake.nix`, run `nix flake lock` if inputs changed, and commit
  `flake.lock`. Do not ask contributors to install tools globally.

## Commits

- One commit per logical change, written as it happens. History explains **why**.
- Conventional prefixes: `feat`, `fix`, `docs`, `test`, `build`, `ci`, `chore`, `refactor`.
- No `Co-Authored-By` trailers.

## Markdown

Tables are aligned: every row starts and ends with a pipe, and pipes line up with the header
(`MD055`/`MD060`, see `.markdownlint-cli2.yaml`). CI enforces it.

## Architecture decisions

Significant decisions get an ADR in [docs/adr/](docs/adr/), using the template in
[0001](docs/adr/0001-record-architecture-decisions.md).
