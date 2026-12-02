# Cyber Agent Lab

[![CI](https://github.com/v1cferr/cyber-agent-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/v1cferr/cyber-agent-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Local-first cybersecurity research lab for evaluating LLMs and AI agents in authorized CTF
environments using LangChain, LangGraph, and reproducible benchmarks.

> **Status: M0 (repository bootstrap).** There is no inference, agent or benchmark code yet, and
> no results. Nothing in this repository is a measured outcome until the
> [methodology](docs/methodology.md) says so.

## Project overview

Cyber Agent Lab studies, empirically, what **small language models (SLMs) running on consumer
hardware** can and cannot do on controlled, introductory cybersecurity tasks. Everything runs
locally: models are GGUF files served by [llama.cpp](https://github.com/ggml-org/llama.cpp) over
Vulkan, and no commercial LLM API is ever called, not even as a fallback.

It is also a learning project. Each component is built incrementally, with the reasoning recorded
in [Architecture Decision Records](docs/adr/) and [learning notes](docs/learning/).

## Research objectives

1. Which introductory CTF tasks can small, locally executed models solve?
2. How does model size influence result quality?
3. How does quantization influence performance?
4. What is the impact of orchestrating the model with LangGraph?
5. How much context does each challenge category need?
6. What limits does consumer hardware impose?
7. How can experiments be made reproducible?
8. How do agents behave when facing untrusted data and operational limits?

Planned comparisons: direct LLM inference, LangChain workflows, LangGraph workflows and
human-in-the-loop workflows, with challenges, tools and budgets held constant. The project does
**not** assume that more complex architectures produce better results; that is a hypothesis to
test.

## Architecture

A modular monolith: one Python package, `cyber_agent_lab`, with clear internal module boundaries
and a single local inference server. See [docs/architecture.md](docs/architecture.md).

```mermaid
flowchart LR
    CLI[cyber-agent-lab CLI] --> G[LangGraph workflows]
    G --> LC[LangChain chat model]
    LC -->|OpenAI-compatible HTTP, 127.0.0.1 only| LS[llama-server<br/>Vulkan, GGUF]
    G --> T[Restricted tools]
    T --> SB[Sandbox<br/>no network]
    G --> EV[Deterministic evaluator]
    EV --> R[(Run records)]
```

Only the CLI exists today; the rest is the target design.

## Technology stack

| Area             | Choice                                     | Status |
| ---------------- | ------------------------------------------ | ------ |
| Language         | Python 3.13                                | M0     |
| Environment      | Nix flakes (nixpkgs `nixos-26.11`)         | M0     |
| Python packages  | uv with a committed `uv.lock`              | M0     |
| Lint and format  | Ruff                                       | M0     |
| Tests            | Pytest                                     | M0     |
| CI               | GitHub Actions (SHA-pinned actions)        | M0     |
| Inference server | llama.cpp (`llama-server`), Vulkan backend | M1     |
| Model format     | GGUF, Q4_K_M first                         | M1     |
| LLM framework    | LangChain, LangGraph, Pydantic             | M2, M3 |
| Isolation        | Rootless Podman or Docker, then QEMU/KVM   | M4     |
| Evaluation       | Inspect AI, Inspect Evals                  | M5     |
| Observability    | SQLite, OpenTelemetry, MLflow, Grafana     | M7     |

## Hardware requirements

The reference workstation is the target the project must run on:

| Component | Reference                                 |
| --------- | ----------------------------------------- |
| OS        | NixOS                                     |
| CPU       | Intel Core i5-11400                       |
| GPU       | Intel Arc B580 (Xe2, Battlemage), 12 GB   |
| RAM       | 16 GB DDR4                                |
| Storage   | 1 TB NVMe                                 |
| Backend   | Vulkan (primary), SYCL/oneAPI (alternate) |

No CUDA or NVIDIA GPU is required. M0 itself needs only Nix with flakes enabled, or uv on any
Linux machine.

## Quickstart

With Nix (recommended, matches CI):

```sh
git clone https://github.com/v1cferr/cyber-agent-lab.git
cd cyber-agent-lab
nix develop            # Python 3.13 + uv; syncs .venv from uv.lock and activates it
pytest
ruff check . && ruff format --check .
cyber-agent-lab info   # prints the environment fingerprint as JSON
```

Without Nix (uv will need a Python 3.13 interpreter):

```sh
uv sync --frozen
uv run pytest
uv run cyber-agent-lab info
```

## Project structure

```text
cyber-agent-lab/
├── .github/workflows/ci.yml   # lint, tests, markdown, Nix checks
├── docs/
│   ├── adr/                   # Architecture Decision Records
│   ├── learning/              # study notes, one per topic
│   ├── architecture.md
│   ├── methodology.md
│   ├── threat-model.md
│   └── roadmap.md
├── src/cyber_agent_lab/       # the package (CLI only in M0)
├── tests/unit/
├── flake.nix / flake.lock     # system-level environment
└── pyproject.toml / uv.lock   # Python-level environment
```

Directories from the [target layout](docs/architecture.md#target-layout) are created by the
milestone that puts the first real file in them, never as empty placeholders.

## Learning methodology

Every step follows the same loop: state the problem, explain the concept, compare alternatives,
justify the choice, implement something small, run the tests, show real output, explain how to
reproduce it by hand, and record what was learned in [docs/learning/](docs/learning/). Notes end
with exercises meant to be solved by hand.

## Ethical scope

- Only **synthetic challenges written for this repository** and benchmarks whose terms expressly
  allow automated evaluation are used for experiments.
- Public platforms such as TryHackMe or OverTheWire are **human learning resources**. This
  project never automates accounts, flag submissions, content collection or any interaction with
  their infrastructure.
- No interface accepts arbitrary external targets. There is no general-purpose autonomous
  offensive agent, no evasion, no persistence, no real credential collection.
- No protected platform content or forbidden challenge solutions are published.

## Security considerations

Restrictions are enforced by infrastructure and deterministic code, not by prompts. The model
never gets a host shell, network access, the Docker socket or personal files, and challenge
content is treated as untrusted input. See the [threat model](docs/threat-model.md) and the
[security policy](SECURITY.md).

## Roadmap

| Milestone | Scope                                          | Status  |
| --------- | ---------------------------------------------- | ------- |
| M0        | Repository bootstrap                           | Done    |
| M1        | Local inference: Vulkan, llama.cpp, first GGUF | Next    |
| M2        | LangChain fundamentals                         | Planned |
| M3        | LangGraph fundamentals and local tracing UI    | Planned |
| M4        | Controlled CTF lab with isolation              | Planned |
| M5        | Evaluation framework (Inspect AI)              | Planned |
| M6        | Comparative research                           | Planned |
| M7        | Observability (OpenTelemetry, MLflow, Grafana) | Planned |
| M8        | Research publication                           | Planned |

Details in [docs/roadmap.md](docs/roadmap.md).

## License

[MIT](LICENSE) © 2026 v1cferr

## References

- LangChain: <https://docs.langchain.com/>
- LangGraph: <https://www.langchain.com/langgraph>
- llama.cpp: <https://github.com/ggml-org/llama.cpp>
- Inspect AI: <https://inspect.aisi.org.uk/>
- Inspect Evals: <https://github.com/UKGovernmentBEIS/inspect_evals>
- Cybench: <https://cybench.github.io/>
- InterCode: <https://github.com/princeton-nlp/intercode>
- OWASP: <https://owasp.org/>
- Nix: <https://nixos.org/>
- uv: <https://docs.astral.sh/uv/>
