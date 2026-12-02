# 0004. Modular monolith with modules created on demand

- Status: Accepted
- Date: 2026-12-02

## Context

The target layout lists many modules (`inference`, `agents`, `graphs`, `state`, `tools`,
`policies`, `sandbox`, `evaluation`, `observability`) and top-level directories. Few of them have
any code yet.

## Decision

- Keep a single package, `cyber_agent_lab`, with internal module boundaries. No microservices,
  no multi-agent architecture, no RAG or vector database, no frontend in the first phase.
- Create a module or directory only when its first real file exists. The target layout lives in
  [docs/architecture.md](../architecture.md), not in empty folders.
- Add each third-party dependency in the same change as the first code that imports it.

## Alternatives considered

- **Scaffold every module up front** with empty `__init__.py` files. It looks complete, but it
  produces dead code, implies decisions that have not been made, and hides which parts are real.
- **Separate packages per concern.** Premature; boundaries are not yet known well enough to be
  worth the packaging cost.

## Consequences

The repository looks smaller than the plan, and that is intentional: what exists is what works.
The architecture document has to be kept honest about which modules are implemented.
