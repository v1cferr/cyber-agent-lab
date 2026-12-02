# Architecture

## Style: modular monolith

One Python package (`cyber_agent_lab`), one process per run, one local inference server. Module
boundaries are enforced by convention and tests, not by network calls. This keeps experiments
cheap to run and easy to reproduce. Splitting into services would add failure modes (network,
serialization, deployment) that say nothing about the research questions.
See [ADR 0004](adr/0004-modular-monolith-with-on-demand-modules.md).

## Runtime view (target)

```mermaid
flowchart TB
    subgraph host[Host: NixOS workstation]
        CLI[cyber-agent-lab CLI]
        subgraph pkg[cyber_agent_lab package]
            GR[graphs<br/>LangGraph StateGraphs]
            AG[agents<br/>prompting strategies]
            INF[inference<br/>LangChain chat model client]
            TL[tools<br/>typed, restricted]
            PO[policies<br/>default-deny checks]
            EV[evaluation<br/>deterministic scoring]
            OB[observability<br/>run records]
        end
        LS[llama-server<br/>127.0.0.1, Vulkan]
    end
    subgraph sbx[Sandbox: no network, resource limits]
        CH[Synthetic challenge files]
    end

    CLI --> GR
    GR --> AG --> INF -->|HTTP /v1/chat/completions| LS
    GR --> TL
    TL --> PO
    PO -->|allowed calls only| CH
    GR --> EV --> OB
```

The trust boundary that matters most is between **model output** and **anything that acts on
it**. Model output is untrusted data: it is parsed into Pydantic schemas, checked by `policies`,
and only then turned into a tool call with a fixed, typed interface. See the
[threat model](threat-model.md).

## Module responsibilities

| Module          | Responsibility                                               | Milestone |
| --------------- | ------------------------------------------------------------ | --------- |
| `cli`           | Entry point; `info` prints the environment fingerprint       | M0        |
| `inference`     | Model registry, LangChain client for llama-server, metrics   | M1, M2    |
| `agents`        | Prompt templates and single-model strategies                 | M2        |
| `tools`         | Narrow, typed tools (for example "read file from challenge") | M2, M4    |
| `state`         | LangGraph state schemas and reducers                         | M3        |
| `graphs`        | LangGraph workflows                                          | M3        |
| `policies`      | Default-deny rules applied before every tool call            | M4        |
| `sandbox`       | Disposable, network-less execution environments              | M4        |
| `evaluation`    | Deterministic answer validation, metrics, Inspect AI bridge  | M3, M5    |
| `observability` | Structured run records, later SQLite and OpenTelemetry       | M5, M7    |

## Target layout

```text
cyber-agent-lab/
├── configs/{models,agents,benchmarks}/   # declarative, versioned configuration
├── src/cyber_agent_lab/                  # modules from the table above
├── benchmarks/{fixtures,adapters}/       # own synthetic challenges, external adapters
├── sandbox/                              # container/VM definitions
├── experiments/{baselines,comparisons}/  # experiment definitions (not outputs)
├── results/                              # reviewed, publishable results only
├── scripts/                              # small operational helpers
├── tests/{unit,integration}/
└── docs/{adr,learning}/
```

This is a target, not a checklist. A directory or module is created by the milestone that puts
its first real file in it. Today only `cli` exists.

## Environment layers

| Layer                | Owner                 | Lock         |
| -------------------- | --------------------- | ------------ |
| GPU driver, kernel   | Host NixOS config     | out of scope |
| System tools, Python | `flake.nix`           | `flake.lock` |
| Python packages      | `pyproject.toml` (uv) | `uv.lock`    |
| Models               | `configs/models/`     | SHA-256 (M1) |

See [ADR 0002](adr/0002-nix-flake-and-uv-for-reproducible-environments.md).
